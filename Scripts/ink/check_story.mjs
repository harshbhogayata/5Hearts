#!/usr/bin/env node
// check_story.mjs: proves the Ink story files in Story/ follow the format in Story/README.md and play
// cleanly on every branch. Run it from anywhere:
//
//   node Scripts/ink/check_story.mjs [files…] [--runs N] [--seed N] [--max-steps N] [--compare <script.md>]…
//   node Scripts/ink/check_story.mjs --transcript <file> [--seed N] [--sea random|ask|command|tie]
//
//   files          Story files, by name or path (".ink" optional). Default: chapter_template chapter00
//                  chapter00_barks chapter01 chapter01_barks chapter02 chapter02_barks. A file whose name
//                  ends in "_barks" is checked as a barks file.
//   --runs N       Random playthroughs per story file (default 3000).
//   --seed N       Seed for the random playthroughs (default 1), so a failing run can be replayed.
//   --max-steps N  Lines plus choices one run may take before it counts as a loop (default 5000).
//   --compare md   Also compare every spoken line in a written chapter script (Docs/chapters/*.md) with
//                  the spoken lines in the Ink files converted from it: the files whose source names the
//                  script's file name (all of them, minus the template, if none does). Reports script
//                  lines missing from the Ink and Ink lines that aren't in the script. Lines marked
//                  "// NEW:" in the Ink are listed, not failed. Also reads the script's "Choice ids"
//                  table and checks each variable's options and its do-nothing default, and its "Heart
//                  values" table (rows ending "| +N | +N |") against the steps the Ink's stretches add.
//                  Give --compare more than once to check several chapters in one go.
//   --transcript f Play one full run of file f with --seed and print it as readable text: lines,
//                  commands, the choices offered, the one picked, each chNN_ variable as it's set, the
//                  counts the game writes at each stretch end (--sea picks how), and Heart values.
//
// For each story file it:
//   - compiles it (INCLUDE resolves against the file's folder), printing every error and warning;
//   - checks the source: no legacy "# choice:" tags; a knot with ">>> scene" has it as its first line,
//     once (a warning if the file's first knot has none, or if ">>> control" doesn't follow); every
//     bark=<knot> on a command names a knot in the chapter's barks file (chapter01 -> chapter01_barks);
//     in barks files, every knot ends with "-> END" and nothing assigns a chNN_ variable;
//   - plays --runs random playthroughs and checks every output line (blank lines are skipped): a ">>>"
//     command whose verb is in the README's command table, with the right arguments, or "SPEAKER: text"
//     (capitals, spaces, hyphens, apostrophes); tags only how:, inner, count: (spoken lines only),
//     timer:, until:, timeout:; timeout with exactly one of timer or until, on the last line before
//     the choices, within the number of choices; hidden choices only @trigger:<id> (after a ">>> roam"
//     in the same scene, never mixed with dialogue choices, with a sticky exit), @stand or @silent (on a
//     choice with a timer, next to a visible one) or @timeout (on a timer or until choice, beside a
//     visible one, and the choice the timeout picks); no choice tags; every ">>> start" stopped once;
//   - fails a run that errors, loops past --max-steps or stops anywhere but the end;
//     a roam line with auto= offers exactly one sticky exit;
//   - before each run, fills earlier chapters' chNN_ variables with random documented options, as the
//     game restores them from the log, so branches on earlier choices play both ways;
//   - plays the game's side of the sea's counts: at each ">>> stretch end <id>" it writes sea_asks and
//     sea_commands (random mixes on the random runs), then checks that a stretch begins before it ends,
//     never nests and scores once a run; that Ink reads and clears both counts before the next choice;
//     that more asks adds a step to one trust_ value only, more commands the same step to the matching
//     fear_ value only, and a tie adds neither; and that nothing else changes a Heart value where the
//     chapter's script says so (HEART_EXPECT below);
//   - for a file with stretches, plays extra runs where every stretch is all asks (choosing no trigger
//     named "command"), all commands (choosing one whenever offered) or a tie, and checks the totals
//     against HEART_EXPECT: the Heart's range, where counting starts, and the end values;
//   - reports, per chNN_ variable, the values reached (every option documented in the VAR's comment in
//     globals.ink must be reached), runs that never set one of this chapter's variables, variables that
//     change more than once in a run (as the game would log them: two sets inside one step, with no line
//     or choice between, count once) or are set by the wrong chapter's file, Heart values that change,
//     and knots and stitches never visited;
//   - plays extra "idle" runs that take the timeout on every timer or until choice and the exit in every
//     roam area, and reports what doing nothing records;
//   - for barks files, jumps to every knot and plays it to the end instead, 12 times in a row so a
//     shuffled pool shows all its calls; barks may only speak, cue and wait.
//
// Exits 1 if anything fails, 0 if everything passes.

import fs from 'fs';
import path from 'path';
import { createRequire } from 'module';
import { fileURLToPath } from 'url';

const require = createRequire(import.meta.url);
const { Compiler, CompilerOptions, Story } = require('inkjs/full');

const HERE = path.dirname(fileURLToPath(import.meta.url));
const REPO = path.resolve(HERE, '..', '..');
const STORY_DIR = path.join(REPO, 'Story');
const DEFAULT_FILES = ['chapter_template', 'chapter00', 'chapter00_barks', 'chapter01', 'chapter01_barks', 'chapter02', 'chapter02_barks'];

// What each chapter's script says about Heart values, by story file. "still": nothing changes them, on any
// path. Otherwise: the Heart whose trust_/fear_ values the chapter moves, the most each can reach (from 0),
// whether they may change only at the end of a counted stretch, and the knot where counting starts. A file
// not listed gets only the per-stretch checks.
const HEART_EXPECT = {
  'chapter00.ink': { still: true },
  'chapter01.ink': { still: true },
  'chapter02.ink': { heart: 'jaladhi', max: 6, onlyAtStretchEnds: true, countingStarts: 's13_joy_ride' },
};

// ---------------------------------------------------------------------------------------------------
// Arguments

function parseArgs(argv) {
  const o = { files: [], runs: 3000, seed: 1, maxSteps: 5000, compare: [], transcript: null, sea: 'random', idleRuns: 200, heartRuns: 100, barkPlays: 12 };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    const next = () => {
      if (i + 1 >= argv.length) die(`${a} needs a value`);
      return argv[++i];
    };
    if (a === '--runs') o.runs = int(next(), a);
    else if (a === '--seed') o.seed = int(next(), a);
    else if (a === '--max-steps') o.maxSteps = int(next(), a);
    else if (a === '--compare') o.compare.push(next());
    else if (a === '--transcript') o.transcript = next();
    else if (a === '--sea') {
      o.sea = next();
      if (!SEA_POLICIES[o.sea]) die(`--sea takes ${Object.keys(SEA_POLICIES).join(', ')}, got "${o.sea}"`);
    }
    else if (a === '-h' || a === '--help') {
      const src = fs.readFileSync(fileURLToPath(import.meta.url), 'utf8');
      console.log(src.split('\n').filter(l => l.startsWith('//')).map(l => l.replace(/^\/\/ ?/, '')).join('\n'));
      process.exit(0);
    } else if (a.startsWith('--')) die(`unknown option ${a}`);
    else o.files.push(a);
  }
  if (!o.files.length) o.files = o.transcript ? [] : DEFAULT_FILES.slice();
  return o;
}
function int(s, name) {
  const n = Number(s);
  if (!Number.isInteger(n) || n < 0) die(`${name} needs a whole number, got "${s}"`);
  return n;
}
function die(msg) {
  console.error(`check_story: ${msg}`);
  process.exit(2);
}
function resolveStoryFile(name) {
  const tries = [name, `${name}.ink`, path.join(STORY_DIR, name), path.join(STORY_DIR, `${name}.ink`)];
  for (const t of tries) if (fs.existsSync(t) && fs.statSync(t).isFile()) return path.resolve(t);
  die(`can't find story file "${name}"`);
}

// ---------------------------------------------------------------------------------------------------
// The contract, read from Story/README.md so the checker stays in step with it

function readContract() {
  const fallback = {
    verbs: ['scene', 'control', 'do', 'start', 'stop', 'reach', 'wait', 'cue', 'roam'],
    controlArgs: ['on', 'off', 'look'],
    cueKinds: ['music', 'sound', 'camera', 'anim', 'vfx', 'light', 'text'],
    note: null,
  };
  const readme = path.join(STORY_DIR, 'README.md');
  if (!fs.existsSync(readme)) return { ...fallback, note: 'Story/README.md not found; using the built-in command list' };
  const rows = fs.readFileSync(readme, 'utf8').split('\n').filter(l => /^\|\s*`>>> \w+/.test(l));
  // A row can name more than one verb: "| `>>> start <action>` / `>>> stop <action>` | …"
  const verbs = [...new Set(rows.flatMap(l => [...l.split('|')[1].matchAll(/`>>> (\w+)/g)].map(m => m[1])))];
  const controlRow = rows.find(l => /`>>> control/.test(l));
  const cueRow = rows.find(l => /`>>> cue/.test(l));
  const controlArgs = controlRow ? [...controlRow.split('|')[1].matchAll(/`(?:>>> control )?(\w+)`/g)].map(m => m[1]) : [];
  const kindsText = cueRow ? (cueRow.split('Kinds:')[1] || '') : '';
  const cueKinds = [...kindsText.matchAll(/`(\w+)`/g)].map(m => m[1]);
  if (!verbs.length || !controlArgs.length || !cueKinds.length)
    return { ...fallback, note: "couldn't read the command table in Story/README.md; using the built-in list" };
  return { verbs, controlArgs, cueKinds, note: null };
}
const CONTRACT = readContract();

// ---------------------------------------------------------------------------------------------------
// Compiling

function compileFile(file) {
  const errors = [], warnings = [], authorNotes = [];
  const handler = (msg, type) => {
    if (type === 2) errors.push(msg);
    else if (type === 1) warnings.push(msg);
    else authorNotes.push(msg);
  };
  const fileHandler = {
    ResolveInkFilename: n => path.resolve(path.dirname(file), n),
    LoadInkFileContents: f => fs.readFileSync(f, 'utf8'),
  };
  const source = fs.readFileSync(file, 'utf8');
  let story = null;
  try {
    // countAllVisits so every knot, stitch and label records visits for the coverage report.
    story = new Compiler(source, new CompilerOptions(file, [], true, handler, fileHandler)).Compile();
  } catch (e) {
    errors.push(String(e && e.message ? e.message : e));
  }
  if (errors.length) story = null;
  const includes = [...source.matchAll(/^\s*INCLUDE\s+(\S+)/gm)].map(m => path.resolve(path.dirname(file), m[1]));
  const allSource = [source, ...includes.filter(f => fs.existsSync(f)).map(f => fs.readFileSync(f, 'utf8'))].join('\n');
  return { file, name: path.basename(file), source, allSource, story, json: story ? story.ToJson() : null, errors, warnings, authorNotes };
}

// Options for each logged choice, from its VAR's comment: VAR ch01_wire = ""  // "gave" or "kept": …
function documentedOptions(allSource) {
  const out = new Map();
  for (const m of allSource.matchAll(/^\s*VAR\s+(ch\d\d_\w+)\s*=\s*""\s*(?:\/\/\s*(.*))?$/gm)) {
    const lead = (m[2] || '').match(/^((?:"\w+"(?:\s*,\s*|\s+or\s+|\s*)?)+)/);
    out.set(m[1], lead ? [...lead[1].matchAll(/"(\w+)"/g)].map(x => x[1]) : []);
  }
  return out;
}

// ---------------------------------------------------------------------------------------------------
// Static checks on the source

function stripComment(line) {
  return line.replace(/\/\/.*$/, '');
}

function sourceKnots(source) {
  // [{name, lines:[{text, no}]}] for each top-level knot (functions left out).
  const knots = [];
  let cur = null;
  source.split('\n').forEach((raw, i) => {
    // "=== name ===" starts a knot; "= name" (one "=") is a stitch inside it.
    const m = raw.match(/^\s*={2,}\s*(function\s+)?(\w+)/);
    if (m) {
      cur = m[1] ? null : { name: m[2], lines: [] };
      if (cur) knots.push(cur);
      return;
    }
    if (cur) cur.lines.push({ text: raw, no: i + 1 });
  });
  return knots;
}

function staticChecks(c, isBarks) {
  const errors = [], warnings = [];
  c.source.split('\n').forEach((raw, i) => {
    const code = stripComment(raw);
    if (/#\s*choice\s*:/.test(code)) errors.push(`line ${i + 1}: legacy "# choice:" tag; set the chNN_ variable instead`);
    if (/#\s*hidden_unless_paused/.test(code)) errors.push(`line ${i + 1}: "# hidden_unless_paused" isn't part of the format; use a hidden @stand/@silent choice`);
    if (isBarks && /~\s*ch\d\d_\w+\s*(=|\+=|-=|\+\+|--)/.test(code)) errors.push(`line ${i + 1}: barks never set chNN_ variables`);
  });
  // Every bark=<knot> names a knot in this chapter's barks file (chapter01.ink -> chapter01_barks.ink).
  if (!isBarks) {
    const refs = [];
    c.source.split('\n').forEach((raw, i) => {
      for (const m of stripComment(raw).matchAll(/^\s*>>> \w+ .*?\bbark=(\S+)/g)) refs.push({ knot: m[1], line: i + 1 });
    });
    if (refs.length) {
      const barksFile = c.file.replace(/\.ink$/, '_barks.ink');
      if (!fs.existsSync(barksFile)) errors.push(`bark= used (line ${refs[0].line}) but there's no ${path.basename(barksFile)}`);
      else {
        const knots = new Set(sourceKnots(fs.readFileSync(barksFile, 'utf8')).map(k => k.name));
        for (const r of refs) if (!knots.has(r.knot)) errors.push(`line ${r.line}: bark=${r.knot} isn't a knot in ${path.basename(barksFile)}`);
      }
    }
  }
  sourceKnots(c.source).forEach((k, i) => {
    const code = k.lines.map(l => ({ ...l, code: stripComment(l.text).trim() })).filter(l => l.code);
    if (isBarks) {
      const last = code[code.length - 1];
      if (!last || last.code !== '-> END') errors.push(`bark ${k.name} doesn't end with "-> END"`);
      return;
    }
    const scenes = code.filter(l => /^>>> scene\b/.test(l.code));
    // A file's first knot opens a scene. Later knots may carry on the one before (helpers, tunnels).
    if (!scenes.length) { if (i === 0) warnings.push(`first knot ${k.name} has no ">>> scene" at its top`); return; }
    if (code[0] !== scenes[0]) errors.push(`knot ${k.name}: ">>> scene" must be its first line (line ${scenes[0].no})`);
    if (scenes.length > 1) errors.push(`knot ${k.name}: more than one ">>> scene" (lines ${scenes.map(s => s.no).join(', ')})`);
    if (!code[1] || !/^>>> control\b/.test(code[1].code)) warnings.push(`knot ${k.name}: no ">>> control" right after ">>> scene"; control carries over from the last scene`);
  });
  return { errors, warnings };
}

// ---------------------------------------------------------------------------------------------------
// Validating what the story outputs

const SPEAKER_LINE = /^([A-Z](?:[A-Z' -]*[A-Z])?): (\S.*)$/;
const ID = '[a-z0-9_]+';

// The key=value details after a command's id: auto and nudge are seconds, bark is a knot id, and
// nudge and bark come together.
function detailProblem(rest) {
  const d = new Map([...rest.matchAll(/ ([a-z_]+)=(\S+)/g)].map(m => [m[1], m[2]]));
  const secs = v => /^\d+(\.\d+)?$/.test(v) && Number(v) > 0;
  if (d.has('auto') && !secs(d.get('auto'))) return 'auto';
  if (d.has('nudge') && !secs(d.get('nudge'))) return 'nudge';
  if (d.has('bark') && !new RegExp(`^${ID}$`).test(d.get('bark'))) return 'bark';
  if (d.has('nudge') !== d.has('bark')) return 'nudge/bark';
  return null;
}

function checkCommand(text) {
  const m = text.match(/^>>> (\S+)(?: (.*))?$/);
  if (!m) return `malformed command "${text}"`;
  const [, verb, rest = ''] = m;
  if (!CONTRACT.verbs.includes(verb)) return `unknown command verb "${verb}" (the README's table has ${CONTRACT.verbs.join(', ')})`;
  const ok = {
    scene: () => new RegExp(`^${ID}$`).test(rest),
    control: () => CONTRACT.controlArgs.includes(rest),
    do: () => new RegExp(`^${ID}( [a-z_]+=[A-Za-z0-9_.]+)*$`).test(rest) && !detailProblem(rest),
    start: () => new RegExp(`^${ID}$`).test(rest),
    stop: () => new RegExp(`^${ID}$`).test(rest),
    reach: () => new RegExp(`^${ID}$`).test(rest),
    wait: () => /^\d+(\.\d+)?$/.test(rest) && Number(rest) > 0,
    // A roam area can carry a hint for lingering: ">>> roam market nudge=180 bark=market_lingered", and
    // close by itself: ">>> roam market_steps auto=20".
    roam: () => new RegExp(`^${ID}( (nudge|bark|auto)=[A-Za-z0-9_.]+)*$`).test(rest) && !detailProblem(rest),
    stretch: () => new RegExp(`^(begin|end) ${ID}$`).test(rest),
    cue: () => {
      const c = rest.match(new RegExp(`^(\\w+) (${ID})(?: (.*))?$`));
      if (!c || !CONTRACT.cueKinds.includes(c[1])) return false;
      return c[1] === 'text' ? !!(c[3] && c[3].trim()) : c[3] === undefined;
    },
  }[verb];
  if (ok ? !ok() : !new RegExp(`^${ID}`).test(rest)) {
    const shape = {
      scene: '>>> scene <id>', control: `>>> control ${CONTRACT.controlArgs.join('|')}`,
      do: '>>> do <action> [key=value …]: auto=<seconds>, nudge=<seconds> with bark=<knot>',
      start: '>>> start <action>', stop: '>>> stop <action>',
      reach: '>>> reach <marker>', wait: '>>> wait <seconds>', roam: '>>> roam <area> [nudge=<seconds> bark=<knot>] [auto=<seconds>]',
      stretch: '>>> stretch begin|end <id>',
      cue: `>>> cue <${CONTRACT.cueKinds.join('|')}> <id>, and for text the words after the id`,
    }[verb] || `>>> ${verb} <id>`;
    return `bad arguments in "${text}" (expected ${shape}; ids are lower_snake_case)`;
  }
  return null;
}

function checkTags(tags, isCommand) {
  const errs = [];
  let timer = null, timeout = null, until = null, count = null;
  for (const t of tags) {
    let m;
    if (t === 'inner') { if (isCommand) errs.push('"# inner" on a command'); }
    else if ((m = t.match(/^how:\s*(.*)$/))) {
      if (!m[1].trim()) errs.push('"# how:" with nothing after it');
      if (isCommand) errs.push('"# how:" on a command');
    } else if ((m = t.match(/^count:\s*(.*)$/))) {
      if (!/^\d+$/.test(m[1]) || Number(m[1]) < 1) errs.push(`"# count: ${m[1]}" needs a whole number from 1`);
      else count = Number(m[1]);
      if (isCommand) errs.push('"# count:" on a command; it goes on a spoken line');
    } else if ((m = t.match(/^timer:\s*(.*)$/))) {
      if (!/^\d+(\.\d+)?$/.test(m[1]) || Number(m[1]) <= 0) errs.push(`"# timer: ${m[1]}" needs a number of seconds`);
      else timer = Number(m[1]);
    } else if ((m = t.match(/^until:\s*(.*)$/))) {
      if (!new RegExp(`^${ID}$`).test(m[1])) errs.push(`"# until: ${m[1]}" needs a marker id (lower_snake_case)`);
      else until = m[1];
    } else if ((m = t.match(/^timeout:\s*(.*)$/))) {
      if (!/^\d+$/.test(m[1]) || Number(m[1]) < 1) errs.push(`"# timeout: ${m[1]}" needs a choice number from 1`);
      else timeout = Number(m[1]);
    } else if (/^choice\s*:/.test(t)) errs.push(`legacy tag "# ${t}"; set the chNN_ variable instead`);
    else errs.push(`unknown tag "# ${t}" (allowed: how:, inner, count:, timer:, until:, timeout:)`);
  }
  if (!errs.length) {
    if (timer !== null && until !== null) errs.push('"# timer:" and "# until:" on the same line; a choice closes on one or the other');
    else if (timer !== null && timeout === null) errs.push('"# timer:" needs "# timeout:"');
    else if (until !== null && timeout === null) errs.push('"# until:" needs "# timeout:"');
    else if (timeout !== null && timer === null && until === null) errs.push('"# timeout:" needs "# timer:" or "# until:"');
  }
  return { errs, timer, until, timeout, count };
}

function checkLine(text, tags) {
  const errs = [];
  const isCommand = text.startsWith('>>>');
  if (isCommand) { const e = checkCommand(text); if (e) errs.push(e); }
  else if (!SPEAKER_LINE.test(text)) errs.push(`not a spoken line or a command: "${text}"`);
  const t = checkTags(tags, isCommand);
  return { ...t, errs: errs.concat(t.errs) };
}

function isOnceOnly(story, choice) {
  try {
    const PathClass = choice.targetPath.constructor;
    const r = story.ContentAtPath(new PathClass(choice.sourcePath));
    return r && r.obj && typeof r.obj.onceOnly === 'boolean' ? r.obj.onceOnly : null;
  } catch { return null; }
}

function checkChoicePoint(story, choices, timed, roamActive, roamAuto = false) {
  const errs = [];
  const kinds = choices.map(c => {
    if (!c.text.startsWith('@')) return c.text.trim() ? 'visible' : 'empty';
    if (/^@trigger:[a-z0-9_]+$/.test(c.text)) return 'trigger';
    if (c.text === '@stand' || c.text === '@silent') return 'nothing';
    if (c.text === '@timeout') return 'timeout';
    return 'badhidden';
  });
  choices.forEach((c, i) => {
    if (kinds[i] === 'empty') errs.push('a choice with no text');
    if (kinds[i] === 'badhidden') errs.push(`hidden choice "${c.text}" isn't @trigger:<id>, @stand, @silent or @timeout`);
    if (c.tags && c.tags.length) errs.push(`choice "${c.text}" has tags (${c.tags.join(', ')}); the format uses no choice tags`);
  });
  if (kinds.includes('timeout')) {
    if (!timed) errs.push('@timeout on a choice with no "# timer:" or "# until:"');
    if (!kinds.includes('visible')) errs.push('@timeout is the only answer here; it must sit beside a visible choice');
    if (kinds.filter(k => k === 'timeout').length > 1) errs.push('more than one @timeout');
    else if (timed && timed.timeout >= 1 && timed.timeout <= choices.length && kinds[timed.timeout - 1] !== 'timeout')
      errs.push(`"# timeout: ${timed.timeout}" points at "${choices[timed.timeout - 1].text}", not at @timeout`);
  }
  const triggers = kinds.filter(k => k === 'trigger').length;
  if (triggers) {
    if (triggers !== choices.length) errs.push(`@trigger choices mixed with other choices: ${choices.map(c => c.text).join(' | ')}`);
    if (!roamActive) errs.push(`@trigger choices with no ">>> roam" earlier in the scene: ${choices.map(c => c.text).join(' | ')}`);
    const sticky = choices.filter(c => isOnceOnly(story, c) === false);
    if (!sticky.length) errs.push(`roam area with no sticky exit (a "+" trigger): ${choices.map(c => c.text).join(' | ')}`);
    else if (roamAuto && sticky.length > 1) errs.push(`roam with auto= offers ${sticky.length} sticky exits; the game can only take one: ${sticky.map(c => c.text).join(' | ')}`);
    if (timed) errs.push('a roam area carries "# timer:" or "# until:"');
  }
  if (kinds.includes('nothing')) {
    // Shown as "Remain standing" / "Say nothing" only when timers are paused, so they need a timer.
    if (!timed || timed.timer === null) errs.push(`${choices.filter((c, i) => kinds[i] === 'nothing').map(c => c.text).join(', ')} on a choice without "# timer:"`);
    if (!kinds.includes('visible')) errs.push('@stand/@silent with no visible choice beside it');
  }
  if (timed && (timed.timeout < 1 || timed.timeout > choices.length))
    errs.push(`"# timeout: ${timed.timeout}" but only ${choices.length} choice(s) follow`);
  const texts = choices.map(c => c.text);
  const dup = texts.find((t, i) => texts.indexOf(t) !== i);
  if (dup) errs.push(`two choices offered at once with the same text "${dup}"`);
  return errs;
}

// ---------------------------------------------------------------------------------------------------
// Playing

function rng(seed) {
  // mulberry32
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function watchedVars(story) {
  // Every chNN_, trust_, fear_ and sea_ variable the story knows about.
  const names = [];
  const vs = story.variablesState;
  const keys = vs._globalVariables ? [...vs._globalVariables.keys()] : Object.keys(vs);
  for (const k of keys) if (/^(ch\d\d_|trust_|fear_|sea_)/.test(k)) names.push(k);
  return names;
}
const isHeart = n => /^(trust|fear)_/.test(n);

// Before a run: the game copies earlier chapters' logged choices back into their chNN_ variables. Fill each
// with a random documented option so both sides of every branch on them get played.
function earlierChoices(options, chapterNo, r) {
  const vars = [...options].filter(([n, opts]) => opts.length && chapterNo !== undefined && Number(n.slice(2, 4)) < Number(chapterNo));
  return story => { for (const [n, opts] of vars) story.variablesState.$(n, opts[Math.floor(r() * opts.length)]); };
}

function readVar(story, name) {
  const v = story.variablesState.$(name);
  return v === undefined ? null : v;
}

// One playthrough. policy(choices, ctx) returns the index to pick.
// onEvent(e) receives {type:'line'|'choices'|'pick'|'set'|'knot'|'sea', …} for transcripts.
// setup(story) runs after the reset, before anything plays (earlier chapters' choices).
// sea(id) plays the game's side of the sea's counts: at ">>> stretch end <id>" it returns the completed
// {asks, commands} the game writes into sea_asks and sea_commands. Without it, nothing is written.
function playOnce(story, { policy, maxSteps, watch, startPath = null, onEvent = null, reset = true, setup = null, sea = null }) {
  const errors = [];
  const sets = [];
  if (reset) story.ResetState();
  if (setup) setup(story);
  if (startPath) story.ChoosePathString(startPath);
  const runtimeErrors = [];
  story.onError = (msg, type) => runtimeErrors.push(`${type === 1 ? 'warning' : 'error'}: ${msg}`);
  const before = new Map(watch.map(n => [n, readVar(story, n)]));
  const hearts = watch.filter(isHeart);
  const stretches = [];      // {id, asks, commands, deltas: Map heart -> change, beganIn: knot}
  const heartOutside = [];   // Heart changes that didn't come from a stretch end: {name, value, knot}
  let openStretch = null, beganIn = null, pendingSea = null;
  const begun = new Set();
  const diffVars = () => {
    for (const n of watch) {
      const v = readVar(story, n);
      if (v !== before.get(n)) {
        sets.push({ name: n, value: v, from: before.get(n) });
        if (onEvent) onEvent({ type: 'set', name: n, value: v });
        if (isHeart(n) && !pendingSea) heartOutside.push({ name: n, value: v, knot: lastKnot });
        before.set(n, v);
      }
    }
  };
  // After a stretch end, the next line (or choice, or the end) is where Ink must have read and cleared the
  // counts and applied its step.
  const settleSea = where => {
    if (!pendingSea) return;
    const p = pendingSea;
    pendingSea = null;
    const a = readVar(story, 'sea_asks'), c = readVar(story, 'sea_commands');
    if (a !== 0 || c !== 0)
      errors.push(`the counts written at ">>> stretch end ${p.id}" weren't read and cleared before ${/^"/.test(where) ? 'the next line' : where}; keep a line between the Heart block and the next choice`);
    const deltas = new Map();
    for (const n of hearts) { const d = readVar(story, n) - p.heartsBefore.get(n); if (d) deltas.set(n, d); }
    stretches.push({ id: p.id, asks: p.asks, commands: p.commands, deltas, beganIn: p.beganIn });
  };
  let steps = 0, roamActive = false, roamAuto = false, pendingTimed = null, lastKnot = null, lines = 0;
  const ongoing = new Set(); // actions begun with ">>> start" and not yet stopped
  const knotOf = () => {
    const p = story.state.currentPathString;
    return p ? p.split('.')[0] : null;
  };
  try {
    for (;;) {
      while (story.canContinue) {
        const text = story.Continue().replace(/\s+$/, '');
        // After Continue() the pointer sits just past the line it returned, so this is that line's knot.
        const k = knotOf();
        if (k && k !== lastKnot && !/^\d/.test(k)) { lastKnot = k; if (onEvent) onEvent({ type: 'knot', name: k }); }
        const tags = story.currentTags || [];
        // Ink yields a blank Continue() when a story ends right after a choice or at a bare "-> END".
        // It isn't a line, and the game skips it; a blank line that carries tags is a mistake.
        if (!text.trim()) {
          if (tags.length) errors.push(`tags on a line with no text: # ${tags.join(' # ')}`);
          diffVars();
          continue;
        }
        lines++;
        if (++steps > maxSteps) throw new Error(`no end after ${maxSteps} steps (a loop?)`);
        if (pendingTimed) errors.push(`"# timer:"/"# until:" on "${pendingTimed}", which isn't the last line before the choices`);
        pendingTimed = null;
        const r = checkLine(text, tags);
        for (const e of r.errs) errors.push(e);
        if (r.timeout !== null) pendingTimed = text;
        if (/^>>> scene\b/.test(text)) roamActive = false;
        if (/^>>> roam\b/.test(text)) { roamActive = true; roamAuto = /\bauto=/.test(text); }
        diffVars(); // assignments in this step ran before its line
        settleSea(`"${text}"`);
        let m;
        if ((m = text.match(/^>>> start (\S+)$/))) {
          if (ongoing.has(m[1])) errors.push(`">>> start ${m[1]}" while it's already going`);
          ongoing.add(m[1]);
        } else if ((m = text.match(/^>>> stop (\S+)$/))) {
          if (!ongoing.has(m[1])) errors.push(`">>> stop ${m[1]}" with no ">>> start ${m[1]}" before it`);
          ongoing.delete(m[1]);
        } else if ((m = text.match(/^>>> stretch begin (\S+)$/))) {
          if (openStretch) errors.push(`">>> stretch begin ${m[1]}" inside stretch ${openStretch}; stretches don't nest`);
          if (begun.has(m[1])) errors.push(`stretch ${m[1]} begins twice in one run; each stretch scores once`);
          begun.add(m[1]);
          openStretch = m[1];
          beganIn = lastKnot;
        } else if ((m = text.match(/^>>> stretch end (\S+)$/))) {
          if (openStretch !== m[1]) errors.push(`">>> stretch end ${m[1]}" ${openStretch ? `while stretch ${openStretch} is open` : 'with no ">>> stretch begin" before it'}`);
          openStretch = null;
          // The game's side: it writes the counts now, before it asks Ink for the next line.
          const n = sea ? sea(m[1]) : { asks: 0, commands: 0 };
          for (const [v, x] of [['sea_asks', n.asks], ['sea_commands', n.commands]]) {
            if (story.variablesState.$(v) === null) { errors.push(`">>> stretch end" but ${v} isn't declared (globals.ink)`); continue; }
            story.variablesState.$(v, x);
            before.set(v, x);
          }
          pendingSea = { id: m[1], asks: n.asks, commands: n.commands, beganIn, heartsBefore: new Map(hearts.map(h => [h, readVar(story, h)])) };
        }
        if (onEvent) onEvent({ type: 'line', text, tags });
        if (onEvent && pendingSea && /^>>> stretch end /.test(text)) onEvent({ type: 'sea', id: pendingSea.id, asks: pendingSea.asks, commands: pendingSea.commands });
      }
      const choices = story.currentChoices;
      settleSea(choices.length ? 'the next choice' : 'the end');
      if (!choices.length) break;
      let timed = null;
      if (pendingTimed) {
        const tags = story.currentTags || [];
        const t = checkTags(tags, false);
        timed = { timer: t.timer, until: t.until, timeout: t.timeout };
      }
      for (const e of checkChoicePoint(story, choices, timed, roamActive, roamAuto)) errors.push(e);
      const sticky = choices.map(c => isOnceOnly(story, c) === false);
      if (onEvent) onEvent({ type: 'choices', choices: choices.map(c => c.text), timed });
      const pick = policy(choices, { timed, sticky, isRoam: choices.every(c => c.text.startsWith('@trigger:')) });
      if (onEvent) onEvent({ type: 'pick', index: pick, text: choices[pick].text });
      story.ChooseChoiceIndex(pick);
      pendingTimed = null;
      if (++steps > maxSteps) throw new Error(`no end after ${maxSteps} steps (a loop?)`);
      diffVars();
    }
    if (ongoing.size) errors.push(`still going at the end: ${[...ongoing].map(a => `">>> start ${a}"`).join(', ')} never stopped`);
    if (openStretch) errors.push(`stretch ${openStretch} never ends`);
  } catch (e) {
    errors.push(`run stopped: ${e && e.message ? e.message : e}`);
  }
  for (const e of runtimeErrors) errors.push(`runtime ${e}`);
  if (story.state.hasError) for (const e of story.state.currentErrors || []) errors.push(`runtime error: ${e}`);
  if (story.state.hasWarning) for (const e of story.state.currentWarnings || []) errors.push(`runtime warning: ${e}`);
  return { errors, sets, steps, lines, stretches, heartOutside, endVars: new Map(watch.map(n => [n, readVar(story, n)])) };
}

const randomPolicy = r => choices => Math.floor(r() * choices.length);
// For the all-asks run: never a trigger named for the command (the spoon), if there's anything else.
const openHandPolicy = r => choices => {
  const ok = choices.map((c, i) => i).filter(i => !/command/.test(choices[i].text));
  return ok.length ? ok[Math.floor(r() * ok.length)] : Math.floor(r() * choices.length);
};
// For the all-commands run: a trigger named for the command whenever one is offered.
const fistPolicy = r => choices => {
  const i = choices.findIndex(c => /command/.test(c.text));
  return i >= 0 ? i : Math.floor(r() * choices.length);
};
// The game's side of the sea's counts: what it writes at each stretch end.
const SEA_POLICIES = {
  random: r => () => {
    const asks = Math.floor(r() * 7);
    return { asks, commands: r() < 0.2 ? asks : Math.floor(r() * 7) };
  },
  ask: r => () => ({ asks: 1 + Math.floor(r() * 6), commands: 0 }),
  command: r => () => ({ asks: 0, commands: 1 + Math.floor(r() * 6) }),
  tie: r => () => { const n = Math.floor(r() * 7); return { asks: n, commands: n }; },
};
// "Doing nothing": the timeout on timed choices, the exit in roam areas, anything on the rest.
const idlePolicy = r => (choices, { timed, sticky, isRoam }) => {
  if (timed && timed.timeout >= 1 && timed.timeout <= choices.length) return timed.timeout - 1;
  if (isRoam) { const i = sticky.lastIndexOf(true); if (i >= 0) return i; }
  return Math.floor(r() * choices.length);
};

function namedPaths(story) {
  const out = [];
  const generated = n => /^(c-\d+|g-\d+|s\d*|b|global decl)$/.test(n);
  const walk = (container, prefix, depth) => {
    if (!container || !container.namedContent) return;
    for (const [name, child] of container.namedContent) {
      if (generated(name)) continue;
      const p = prefix ? `${prefix}.${name}` : name;
      out.push(p);
      if (depth < 2) walk(child, p, depth + 1); // knots and their stitches
    }
  };
  walk(story.mainContentContainer, '', 1);
  return out;
}

// ---------------------------------------------------------------------------------------------------
// Reports

let failed = false;
const fail = msg => { failed = true; console.log(`  FAIL ${msg}`); };
const note = msg => console.log(`  ${msg}`);
const warn = msg => console.log(`  warning: ${msg}`);

function tally(errorList) {
  // De-duplicates errors across runs: message -> {count, firstRun}
  const m = new Map();
  for (const { msg, run } of errorList) {
    const e = m.get(msg);
    if (e) e.count++;
    else m.set(msg, { count: 1, firstRun: run });
  }
  return m;
}

function checkStoryFile(c, opts, scriptTable, scriptHearts) {
  const isBarks = /_barks\.ink$/.test(c.name);
  console.log(`\n== ${c.name}${isBarks ? ' (barks)' : ''} ==`);
  for (const e of c.errors) fail(`compile error: ${e}`);
  for (const w of c.warnings) { warn(`compile: ${w}`); }
  for (const a of c.authorNotes) note(`TODO in source: ${a}`);
  if (!c.story) return null;
  note(`compiled: ${c.errors.length} errors, ${c.warnings.length} warnings`);

  const st = staticChecks(c, isBarks);
  for (const e of st.errors) fail(e);
  for (const w of st.warnings) warn(w);

  const story = new Story(c.json);
  const watch = watchedVars(story);
  if (isBarks) return checkBarks(story, c, opts, watch);

  const options = documentedOptions(c.allSource);
  const chapterNo = (c.source.match(/^\s*~\s*chapter\s*=\s*(\d+)/m) || [])[1];
  const own = watch.filter(n => chapterNo !== undefined && n.startsWith(`ch${String(chapterNo).padStart(2, '0')}_`));
  const earlier = [...options.keys()].filter(n => chapterNo !== undefined && Number(n.slice(2, 4)) < Number(chapterNo) && options.get(n).length);
  const setup = earlierChoices(options, chapterNo, rng(opts.seed + 31337));
  const expect = HEART_EXPECT[c.name] || null;
  const hasStretches = /^\s*>>> stretch\b/m.test(c.source);

  const r = rng(opts.seed);
  const rs = rng(opts.seed + 104729);
  const runErrors = [];
  const reached = new Map(watch.map(n => [n, new Map()]));
  const neverSet = new Map(own.map(n => [n, 0]));
  const setHere = new Set();
  const visited = new Set();
  const heartChanges = new Set();
  const stretchSteps = new Map();   // id -> {trust: Set, fear: Set, hearts: Set, ties: n}
  const stretchOrders = new Map();  // "race,harbour,…" -> runs
  const countingStarts = new Set();
  let heartMin = Infinity, heartMax = -Infinity;
  const paths = namedPaths(story);
  let maxSteps = 0, totalLines = 0;
  const runOne = (policy, runIndex, record, seaPolicy) => {
    const res = playOnce(story, { policy, maxSteps: opts.maxSteps, watch, setup, sea: seaPolicy });
    const err = msg => runErrors.push({ msg, run: runIndex });
    for (const e of res.errors) err(e);
    const setCount = new Map();
    for (const s of res.sets) setCount.set(s.name, (setCount.get(s.name) || 0) + 1);
    for (const [n, k] of setCount) if (k > 1 && n.startsWith('ch')) err(`${n} changed ${k} times in one run; the game logs every change, so set each choice once`);
    for (const s of res.sets) {
      if (/^ch\d\d_/.test(s.name)) setHere.add(s.name);
      if (/^ch\d\d_/.test(s.name) && !own.includes(s.name)) err(`${s.name} set by a chapter ${chapterNo} file`);
      if (!isHeart(s.name)) continue;
      heartChanges.add(s.name);
      if (expect && expect.still) err(`${s.name} changed to ${s.value}; this chapter's script says no Heart value changes`);
      if (expect && expect.heart) {
        if (!new RegExp(`^(trust|fear)_${expect.heart}$`).test(s.name)) err(`${s.name} changed; this chapter only moves trust_${expect.heart} and fear_${expect.heart}`);
        else {
          heartMin = Math.min(heartMin, s.value); heartMax = Math.max(heartMax, s.value);
          if (s.value < 0 || s.value > expect.max) err(`${s.name} reached ${s.value}, outside 0 to ${expect.max}`);
        }
      }
    }
    if (expect && expect.onlyAtStretchEnds)
      for (const h of res.heartOutside) err(`${h.name} changed to ${h.value} in ${h.knot}, not at the end of a counted stretch`);
    // The sea's counts: each stretch end adds the same step to trust_ (more asks) or fear_ (more commands).
    for (const sx of res.stretches) {
      const d = [...sx.deltas];
      const shown = d.length ? d.map(([n, v]) => `${n} ${v > 0 ? '+' : ''}${v}`).join(', ') : 'nothing';
      const want = sx.asks > sx.commands ? 'trust' : sx.commands > sx.asks ? 'fear' : null;
      const ok = want ? d.length === 1 && d[0][0].startsWith(`${want}_`) && d[0][1] > 0 : d.length === 0;
      const mix = want === 'trust' ? 'more asks than commands' : want === 'fear' ? 'more commands than asks' : 'a tie';
      if (!ok) { err(`stretch ${sx.id}: the game wrote ${mix}, and Ink changed ${shown}; ${want ? `it should add a step to one ${want}_ value only` : 'a tie adds neither'}`); continue; }
      if (!stretchSteps.has(sx.id)) stretchSteps.set(sx.id, { trust: new Set(), fear: new Set(), hearts: new Set(), ties: 0 });
      const e = stretchSteps.get(sx.id);
      if (want) { e[want].add(d[0][1]); e.hearts.add(d[0][0].replace(/^(trust|fear)_/, '')); } else e.ties++;
    }
    if (res.stretches.length) {
      const order = res.stretches.map(x => x.id).join(', ');
      stretchOrders.set(order, (stretchOrders.get(order) || 0) + 1);
      countingStarts.add(res.stretches[0].beganIn);
      if (expect && expect.countingStarts && res.stretches[0].beganIn !== expect.countingStarts)
        err(`counting starts in ${res.stretches[0].beganIn}; the script starts it in ${expect.countingStarts}`);
    }
    if (record) {
      for (const n of watch) {
        const v = res.endVars.get(n);
        if (/^ch/.test(n) && v !== '' && v !== null) reached.get(n).set(v, (reached.get(n).get(v) || 0) + 1);
      }
      for (const n of own) if (res.endVars.get(n) === '' || res.endVars.get(n) === null) neverSet.set(n, neverSet.get(n) + 1);
      for (const p of paths) if (!visited.has(p) && story.state.VisitCountAtPathString(p) > 0) visited.add(p);
    }
    maxSteps = Math.max(maxSteps, res.steps);
    totalLines += res.lines;
    return res;
  };

  const t0 = Date.now();
  for (let i = 0; i < opts.runs; i++) runOne(randomPolicy(r), i, true, SEA_POLICIES.random(rs));
  const idle = new Map(own.map(n => [n, new Map()]));
  const ri = rng(opts.seed + 7919);
  for (let i = 0; i < opts.idleRuns; i++) {
    const res = runOne(idlePolicy(ri), `idle ${i}`, false, SEA_POLICIES.random(rs));
    for (const n of own) { const v = res.endVars.get(n); idle.get(n).set(v, (idle.get(n).get(v) || 0) + 1); }
  }
  // Whole chapters at the extremes, and with every stretch even.
  const extremes = [];
  if (hasStretches) {
    const kinds = [
      ['ask', 'all asks', openHandPolicy, SEA_POLICIES.ask],
      ['command', 'all commands', fistPolicy, SEA_POLICIES.command],
      ['tie', 'every stretch a tie', randomPolicy, SEA_POLICIES.tie],
    ];
    const rh = rng(opts.seed + 15485863);
    for (const [kind, label, pol, seaPol] of kinds) {
      const ends = new Map();
      for (let i = 0; i < opts.heartRuns; i++) {
        const res = runOne(pol(rh), `${kind} ${i}`, false, seaPol(rh));
        const shownHearts = watch.filter(isHeart).filter(n => res.endVars.get(n) || (expect && expect.heart && n.endsWith(`_${expect.heart}`)));
        const key = watch.filter(isHeart).some(n => res.endVars.get(n)) ? shownHearts.map(n => `${n} ${res.endVars.get(n)}`).join(', ') : 'all 0';
        ends.set(key, (ends.get(key) || 0) + 1);
      }
      extremes.push({ kind, label, ends });
    }
  }
  const runCount = opts.runs + opts.idleRuns + extremes.length * opts.heartRuns;
  const secs = ((Date.now() - t0) / 1000).toFixed(1);

  const errs = tally(runErrors);
  const runDesc = `${opts.runs} random (seed ${opts.seed}) + ${opts.idleRuns} idle${extremes.length ? ` + ${extremes.length * opts.heartRuns} Heart-value` : ''}`;
  if (!errs.size) note(`runs: ${runDesc}, all ended cleanly; every line and choice valid; longest run ${maxSteps} steps; ${secs}s`);
  else {
    fail(`runs: ${runDesc}; ${errs.size} distinct problem(s):`);
    for (const [msg, { count, firstRun }] of errs) console.log(`       ${msg}  [${count}×, first in run ${firstRun}]`);
  }
  if (earlier.length) note(`earlier chapters' choices, filled at random each run as the game restores them: ${earlier.join(', ')}`);

  // Logged choices
  const chVars = watch.filter(n => /^ch\d\d_/.test(n) && (own.includes(n) || setHere.has(n)));
  for (const n of chVars) {
    const vals = reached.get(n);
    const doc = (scriptTable && scriptTable.has(n)) ? scriptTable.get(n).options : (options.get(n) || []);
    const shown = [...vals].map(([v, k]) => `${v} ${k}`).join(', ') || 'never set';
    const missing = doc.filter(o => !vals.has(o));
    const extra = doc.length ? [...vals.keys()].filter(v => !doc.includes(v)) : [];
    let line = `${n}: ${shown}`;
    if (doc.length) line += `  (options: ${doc.join(', ')})`;
    if (missing.length) { fail(`${line}; never reached: ${missing.join(', ')}`); continue; }
    if (extra.length) { fail(`${line}; values not in its documented options: ${extra.join(', ')}`); continue; }
    if (own.includes(n) && neverSet.get(n)) { fail(`${line}; ${neverSet.get(n)} run(s) never set it`); continue; }
    note(line);
  }
  if (options.size && scriptTable) {
    for (const [n, { options: so }] of scriptTable) {
      const g = options.get(n);
      if (own.includes(n) && g && g.length && so.join(',') !== g.join(','))
        fail(`${n}: the script's options (${so.join(', ')}) don't match globals.ink (${g.join(', ')})`);
    }
  }
  if (own.length) {
    const desc = own.map(n => {
      const vals = [...idle.get(n).keys()];
      return `${n}=${vals.map(v => (v === '' ? '(unset)' : v)).join('/')}`;
    }).join(', ');
    note(`doing nothing (timeouts and roam exits; untimed choices random): ${desc}`);
    if (scriptTable) {
      for (const n of own) {
        const want = scriptTable.get(n) && scriptTable.get(n).idle;
        if (!want) continue;
        const got = [...idle.get(n).keys()];
        if (got.length !== 1 || got[0] !== want) fail(`${n}: doing nothing should give "${want}" (the script's table), got ${got.join('/')}`);
      }
    }
  }

  // Heart values
  if (!hasStretches) {
    const msg = heartChanges.size ? `Heart values changed: ${[...heartChanges].join(', ')}` : 'Heart values: unchanged on every run';
    if (expect && expect.still) note(`${msg} (the script: none change)`);
    else note(msg);
  } else checkHearts({ expect, stretchSteps, stretchOrders, countingStarts, extremes, heartMin, heartMax, scriptHearts, runs: runCount });

  const unvisited = paths.filter(p => !visited.has(p));
  if (unvisited.length) fail(`never visited: ${unvisited.join(', ')}`);
  else note(`visited every knot and stitch (${paths.length})`);
  note(`lines played: ${totalLines} over ${runCount} runs`);
  return { story, c };
}

// The Heart-value summary for a file with counted stretches.
function checkHearts({ expect, stretchSteps, stretchOrders, countingStarts, extremes, heartMin, heartMax, scriptHearts, runs }) {
  const orders = [...stretchOrders.keys()];
  if (orders.length !== 1) fail(`Heart values: the stretches don't come in one order on every run: ${[...stretchOrders].map(([o, k]) => `${o} (${k})`).join('; ')}`);
  const ids = orders.length ? orders[0].split(', ') : [];
  const steps = [];
  let consistent = true;
  for (const id of ids) {
    const e = stretchSteps.get(id);
    if (!e) { fail(`Heart values: stretch ${id} never scored a clean result`); consistent = false; continue; }
    const t = [...e.trust], f = [...e.fear];
    if (t.length !== 1 || f.length !== 1 || t[0] !== f[0] || e.hearts.size !== 1) {
      fail(`Heart values: stretch ${id} adds ${t.join('/') || 'nothing'} trust and ${f.join('/') || 'nothing'} fear (${[...e.hearts].join('/')}); it should add one step, the same each way, to one Heart`);
      consistent = false;
      continue;
    }
    steps.push({ id, step: t[0], heart: [...e.hearts][0], ties: e.ties });
  }
  if (consistent) {
    const total = steps.reduce((a, x) => a + x.step, 0);
    note(`Heart values: counted stretches ${steps.map(x => `${x.id} +${x.step}`).join(', ')} (the same step each way on every run; total ${total} each way); counting starts in ${[...countingStarts].join('/')}`);
    note(`Heart values: a tie added neither on all ${steps.reduce((a, x) => a + x.ties, 0)} tied stretches seen; every stretch scored once; Ink read and cleared the counts before every next choice`);
    if (expect && expect.max !== undefined && total !== expect.max) fail(`Heart values: the stretches add up to ${total} each way; the script says 0 to ${expect.max}`);
    if (scriptHearts && scriptHearts.length) {
      const sTable = scriptHearts.map(x => `${x.label} +${x.trust}/+${x.fear}`).join(', ');
      const same = scriptHearts.length === steps.length && scriptHearts.every((x, i) => x.trust === steps[i].step && x.fear === steps[i].step);
      if (same) note(`Heart values: match the script's table, in order: ${sTable}`);
      else fail(`Heart values: the script's table (${sTable}) doesn't match the Ink's stretches (${steps.map(x => `${x.id} +${x.step}`).join(', ')})`);
    }
  }
  if (expect && expect.heart) {
    if (heartMin === Infinity) note(`Heart values: trust_${expect.heart} and fear_${expect.heart} never changed`);
    else note(`Heart values: trust_${expect.heart} and fear_${expect.heart} stayed within 0 to ${expect.max} on all ${runs} runs (highest seen ${heartMax}), and changed only at stretch ends${expect.onlyAtStretchEnds ? ' (nothing before the first counted stretch)' : ''}`);
  }
  for (const x of extremes) {
    const ends = [...x.ends].map(([k, n]) => `${k} (${n})`).join('; ');
    let want = null;
    if (expect && expect.heart) {
      const h = expect.heart;
      want = { ask: `trust_${h} ${expect.max}, fear_${h} 0`, command: `trust_${h} 0, fear_${h} ${expect.max}`, tie: 'all 0' }[x.kind];
    }
    if (want && (x.ends.size !== 1 || !x.ends.has(want))) fail(`${x.label}: ended ${ends}; the script wants ${want === 'all 0' ? 'no Heart value changed' : want}`);
    else note(`${x.label}: ended ${ends}`);
  }
}

function checkBarks(story, c, opts, watch) {
  const knots = [...story.mainContentContainer.namedContent.keys()].filter(n => n !== 'global decl');
  const problems = [];
  let lines = 0;
  const pools = [];
  for (const k of knots) {
    // A bark is lines only: no choices, and it plays to its end. Each is played several times in a row
    // on one state, the way the game calls it, so a shuffled pool goes through all its calls.
    story.ResetState();
    const results = new Set();
    for (let n = 0; n < opts.barkPlays; n++) {
      let choices = 0;
      const played = [];
      const res = playOnce(story, {
        policy: () => { choices++; return 0; }, maxSteps: opts.maxSteps, watch, startPath: k, reset: false,
        onEvent: e => { if (e.type === 'line') played.push(e.text); },
      });
      lines += played.length;
      results.add(played.join('\n'));
      for (const e of res.errors) problems.push(`${k}: ${e}`);
      if (choices) problems.push(`${k}: barks have no choices`);
      if (!played.length) problems.push(`${k}: plays nothing`);
      for (const s of res.sets) if (/^ch\d\d_/.test(s.name)) problems.push(`${k}: sets ${s.name}; barks never set chNN_ variables`);
      for (const s of res.sets) if (/^(trust|fear)_/.test(s.name)) problems.push(`${k}: changes Heart value ${s.name}`);
      for (const l of played) if (!/^>>> (cue|wait)\b/.test(l) && l.startsWith('>>>')) problems.push(`${k}: "${l}" in a bark; barks only speak, cue and wait`);
    }
    if (results.size > 1) pools.push(`${k} (${results.size} different calls)`);
  }
  const root = playOnce(story, { policy: () => 0, maxSteps: opts.maxSteps, watch });
  if (root.lines) problems.push(`starting the barks story at the top plays ${root.lines} line(s); it should play nothing`);
  for (const e of root.errors) problems.push(`top: ${e}`);
  if (problems.length) for (const p of [...new Set(problems)]) fail(p);
  else {
    note(`barks: ${knots.length} knots, each played to its end ${opts.barkPlays} times in a row (${lines} lines), all valid; none sets a chNN_ variable`);
    note(`pools: ${pools.length ? pools.join(', ') : 'none'}`);
  }
  return { story, c };
}

// ---------------------------------------------------------------------------------------------------
// Transcript

function transcript(c, opts) {
  const story = new Story(c.json);
  const watch = watchedVars(story);
  const r = rng(opts.seed);
  const out = [];
  let lastChoices = null;
  const chapterNo = (c.source.match(/^\s*~\s*chapter\s*=\s*(\d+)/m) || [])[1];
  const options = documentedOptions(c.allSource);
  const setup = earlierChoices(options, chapterNo, rng(opts.seed + 31337));
  const policy = { ask: openHandPolicy, command: fistPolicy }[opts.sea] || randomPolicy;
  const res = playOnce(story, {
    policy: policy(r), maxSteps: opts.maxSteps, watch, setup, sea: SEA_POLICIES[opts.sea](rng(opts.seed + 104729)),
    onEvent: e => {
      if (e.type === 'knot') out.push(`\n[${e.name}]`);
      else if (e.type === 'line') {
        const tags = e.tags.length ? `   # ${e.tags.join(' # ')}` : '';
        out.push(e.text.startsWith('>>>') ? `    ${e.text}${tags}` : `${e.text}${tags}`);
      } else if (e.type === 'choices') {
        lastChoices = e.choices;
        const timed = !e.timed ? '' : e.timed.until !== null
          ? ` (until ${e.timed.until}, timeout ${e.timed.timeout})`
          : ` (timer ${e.timed.timer}s, timeout ${e.timed.timeout})`;
        out.push(`  ? choices${timed}: ${e.choices.map((t, i) => `${i + 1}) ${t}`).join('   ')}`);
      } else if (e.type === 'pick') out.push(`  > picked ${e.index + 1}) ${e.text}`);
      else if (e.type === 'set' && /^ch\d\d_/.test(e.name)) out.push(`  ~ ${e.name} = "${e.value}"`);
      else if (e.type === 'set' && /^(trust|fear|sea)_/.test(e.name)) out.push(`  ~ ${e.name} = ${e.value}`);
      else if (e.type === 'sea') out.push(`  [the game writes sea_asks = ${e.asks}, sea_commands = ${e.commands}]`);
    },
  });
  const earlier = [...options.keys()].filter(n => chapterNo !== undefined && Number(n.slice(2, 4)) < Number(chapterNo) && options.get(n).length);
  console.log(`Transcript of ${c.name}, seed ${opts.seed}, sea counts: ${opts.sea}`);
  if (earlier.length) console.log(`Earlier choices: ${earlier.map(n => `${n} = "${story.variablesState.$(n)}"`).join(', ')}`);
  console.log(out.join('\n'));
  console.log(`\n(end: ${res.lines} lines, ${res.steps} steps)`);
  for (const e of [...new Set(res.errors)]) fail(e);
}

// ---------------------------------------------------------------------------------------------------
// Comparing with the written script

const norm = s => s
  .replace(/[“”]/g, '"').replace(/[‘’]/g, "'")
  .replace(/\.\.\./g, '…').replace(/--/g, '—').replace(/[–―]/g, '—')
  .replace(/\*\*|\*|`|_/g, '')
  .replace(/\s+/g, ' ').trim();

function scriptSpokenLines(md) {
  const out = [];
  const marker = /\*\*([A-Z](?:[A-Z' -]*?[A-Z])?)(?::\*\*|\*\*\s*\*\(([^)]*)\)\*\s*:)/g;
  let inFence = false;
  md.split('\n').forEach((line, i) => {
    if (/^\s*```/.test(line)) { inFence = !inFence; return; }
    if (inFence || /^\s*\|/.test(line)) return;
    const ms = [...line.matchAll(marker)];
    if (!ms.length) return;
    const first = line.replace(/^\s*-\s+/, '');
    const inline = ms.length > 1 || !first.startsWith(ms[0][0]);
    ms.forEach((m, k) => {
      const end = k + 1 < ms.length ? ms[k + 1].index : line.length;
      let seg = line.slice(m.index + m[0].length, end).split(/\s→\s/)[0];
      const parts = seg.split(/\*\([^)]*\)\*/).map(norm).filter(Boolean);
      parts.forEach((p, j) => out.push({ speaker: m[1], text: p, key: `${m[1]}: ${p}`, inline: inline && j === parts.length - 1, line: i + 1 }));
    });
  });
  return out;
}

function scriptQuotes(md) {
  const q = new Set();
  let inFence = false;
  for (const line of md.split('\n')) {
    if (/^\s*```/.test(line)) { inFence = !inFence; continue; }
    if (inFence) continue;
    for (const m of line.matchAll(/["“]([^"“”]+)["”]/g)) q.add(norm(m[1]));
  }
  return q;
}

function scriptChoiceTable(md) {
  // "| `ch01_wire` | `gave`, `kept` | `kept` (Kavi's breath runs out) | 1 |"
  const t = new Map();
  for (const line of md.split('\n')) {
    const m = line.match(/^\|\s*`(ch\d\d_\w+)`\s*\|([^|]*)\|([^|]*)\|/);
    if (!m) continue;
    const options = [...m[2].matchAll(/`(\w+)`/g)].map(x => x[1]);
    const idle = (m[3].match(/^\s*`(\w+)`/) || [])[1] || null;
    if (options.length) t.set(m[1], { options, idle });
  }
  return t;
}

function inkSpokenLines(c) {
  // From the compiled story: every output text that is a spoken line, outside tags and choice text.
  const out = [];
  const walk = node => {
    if (Array.isArray(node)) {
      let inTag = 0, inStr = 0;
      for (const x of node) {
        if (x === '#') inTag++;
        else if (x === '/#') inTag = Math.max(0, inTag - 1);
        else if (x === 'str') inStr++;
        else if (x === '/str') inStr = Math.max(0, inStr - 1);
        else if (typeof x === 'string' && x.startsWith('^')) {
          if (inTag || inStr) continue;
          const m = x.slice(1).trim().match(SPEAKER_LINE);
          if (m) out.push({ speaker: m[1], text: norm(m[2]), key: `${m[1]}: ${norm(m[2])}` });
        } else if (x && typeof x === 'object') walk(x);
      }
    } else if (node && typeof node === 'object') {
      for (const v of Object.values(node)) if (v && typeof v === 'object') walk(v);
    }
  };
  walk(JSON.parse(c.json).root);
  // Lines marked NEW in the source: "// NEW:" on the line itself or the line above.
  const newKeys = new Set();
  const src = c.source.split('\n');
  src.forEach((raw, i) => {
    const code = stripComment(raw).replace(/#.*$/, '').trim();
    const m = code.match(SPEAKER_LINE);
    if (!m) return;
    let prev = i - 1;
    while (prev >= 0 && !src[prev].trim()) prev--;
    if (/\/\/\s*NEW:/.test(raw) || (prev >= 0 && /^\s*\/\/\s*NEW:/.test(src[prev]))) newKeys.add(`${m[1]}: ${norm(m[2])}`);
  });
  return { lines: out, newKeys };
}

// The script's "Heart values" table, in order: "| 13, the race | Kavi's "Go!" | … | +1 | +1 |"
function scriptHeartTable(md) {
  const rows = [];
  for (const line of md.split('\n')) {
    const m = line.match(/^\|\s*([^|]+?)\s*\|(?:[^|]*\|){2}\s*\+(\d+)\s*\|\s*\+(\d+)\s*\|\s*$/);
    if (m) rows.push({ label: m[1], trust: Number(m[2]), fear: Number(m[3]) });
  }
  return rows;
}

// An Ink file converted from a script names the script's file in its comments.
function namesScript(c, mdFile) {
  return c.source.includes(path.basename(mdFile));
}

function compare(mdFile, compiled) {
  const shown = mdFile.startsWith(REPO + path.sep) ? path.relative(REPO, mdFile) : mdFile;
  console.log(`\n== compare: ${shown} ==`);
  const md = fs.readFileSync(mdFile, 'utf8');
  const script = scriptSpokenLines(md);
  const quotes = scriptQuotes(md);
  const candidates = compiled.filter(c => c.story && c.name !== 'chapter_template.ink');
  const named = candidates.filter(c => namesScript(c, mdFile));
  const files = named.length ? named : candidates;
  note(`Ink files: ${files.map(c => c.name).join(', ')}`);
  const ink = [], newKeys = new Set();
  for (const c of files) {
    const r = inkSpokenLines(c);
    ink.push(...r.lines.map(l => ({ ...l, file: c.name })));
    for (const k of r.newKeys) newKeys.add(k);
  }
  const inkCount = new Map();
  for (const l of ink) inkCount.set(l.key, (inkCount.get(l.key) || 0) + 1);
  const scriptKeys = new Set(script.map(s => s.key));

  // Exact matches first, then prefixes for inline script lines (speech run on into a stage direction
  // in the same paragraph), longest Ink line first.
  const left = new Map(inkCount);
  const unmatched = [];
  for (const s of script) {
    const n = left.get(s.key) || 0;
    if (n > 0) { left.set(s.key, n - 1); s.match = 'exact'; } else unmatched.push(s);
  }
  const prefixMatches = [], missing = [];
  const inkKeysBySpeaker = new Map();
  for (const l of ink) {
    if (!inkKeysBySpeaker.has(l.speaker)) inkKeysBySpeaker.set(l.speaker, new Set());
    inkKeysBySpeaker.get(l.speaker).add(l.text);
  }
  for (const s of unmatched) {
    let best = null;
    if (s.inline) {
      for (const t of inkKeysBySpeaker.get(s.speaker) || []) {
        if (/[.!?…—]$/.test(t) && s.text.startsWith(`${t} `) && (!best || t.length > best.length)) best = t;
      }
    }
    if (best) { prefixMatches.push({ s, ink: best, rest: s.text.slice(best.length).trim() }); s.match = 'prefix'; }
    else missing.push(s);
  }
  const usedAsPrefix = new Set(prefixMatches.map(p => `${p.s.speaker}: ${p.ink}`));

  const extras = [], quoted = [], marked = [];
  const seen = new Set();
  for (const l of ink) {
    if (seen.has(l.key)) continue;
    seen.add(l.key);
    if (scriptKeys.has(l.key) || usedAsPrefix.has(l.key)) {
      if (newKeys.has(l.key)) warn(`marked NEW but it's in the script: ${l.key}`);
      continue;
    }
    if (newKeys.has(l.key)) marked.push(l);
    else if (quotes.has(l.text)) quoted.push(l);
    else extras.push(l);
  }

  const distinct = new Set(script.map(s => s.key)).size;
  note(`script: ${script.length} spoken lines (${distinct} distinct); Ink: ${ink.length} spoken lines (${inkCount.size} distinct)`);
  if (missing.length) {
    fail(`${missing.length} script line(s) missing from the Ink (or fewer times than the script has them):`);
    for (const s of missing) console.log(`       script line ${s.line}: ${s.key}`);
  } else note('missing from the Ink: none');
  if (prefixMatches.length) {
    note(`matched by the start of a script line whose rest is a stage direction (${prefixMatches.length}); check each "rest" is not speech:`);
    for (const p of prefixMatches) console.log(`       script line ${p.s.line}: ${p.s.speaker}: ${p.ink}   [rest: ${p.rest}]`);
  }
  if (quoted.length) {
    note(`in the Ink, spoken as quoted in the script's directions (${quoted.length}):`);
    for (const l of quoted) console.log(`       ${l.file}: ${l.key}`);
  }
  if (marked.length) {
    note(`new lines, marked // NEW: (${marked.length}):`);
    for (const l of marked) console.log(`       ${l.file}: ${l.key}`);
  } else note('new lines marked // NEW: none');
  if (extras.length) {
    fail(`${extras.length} Ink line(s) not in the script and not marked // NEW:`);
    for (const l of extras) console.log(`       ${l.file}: ${l.key}`);
  } else note('unmarked Ink lines not in the script: none');
}

// ---------------------------------------------------------------------------------------------------

function main() {
  const opts = parseArgs(process.argv.slice(2));
  if (CONTRACT.note) console.log(`warning: ${CONTRACT.note}`);
  if (opts.transcript) {
    const c = compileFile(resolveStoryFile(opts.transcript));
    for (const e of c.errors) fail(`compile error: ${e}`);
    for (const w of c.warnings) warn(`compile: ${w}`);
    if (c.story) transcript(c, opts);
    process.exit(failed ? 1 : 0);
  }
  const scripts = opts.compare.map(f => {
    const file = path.resolve(f);
    if (!fs.existsSync(file)) die(`can't find the script "${f}"`);
    const md = fs.readFileSync(file, 'utf8');
    return { file, table: scriptChoiceTable(md), hearts: scriptHeartTable(md) };
  });
  const scriptTable = scripts.length ? new Map(scripts.flatMap(x => [...x.table])) : null;
  console.log(`check_story: ${opts.files.length} file(s), ${opts.runs} runs each, seed ${opts.seed}`);
  console.log(`commands: ${CONTRACT.verbs.join(', ')}; control ${CONTRACT.controlArgs.join('/')}; cue kinds ${CONTRACT.cueKinds.join(', ')}`);
  const compiled = [];
  for (const f of opts.files) {
    const c = compileFile(resolveStoryFile(f));
    compiled.push(c);
    const own = scripts.filter(x => namesScript(c, x.file));
    checkStoryFile(c, opts, scriptTable, own.length ? own.flatMap(x => x.hearts) : null);
  }
  for (const x of scripts) compare(x.file, compiled);
  console.log(failed ? '\nFAILED' : '\nOK: everything passed');
  process.exit(failed ? 1 : 0);
}

main();
