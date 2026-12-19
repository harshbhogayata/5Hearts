#!/usr/bin/env node
// check_story.mjs: proves the Ink story files in Story/ follow the format in Story/README.md and play
// cleanly on every branch. Run it from anywhere:
//
//   node Scripts/ink/check_story.mjs [files…] [--runs N] [--seed N] [--max-steps N] [--compare <script.md>]
//   node Scripts/ink/check_story.mjs --transcript <file> [--seed N]
//
//   files          Story files, by name or path (".ink" optional). Default: chapter_template chapter00
//                  chapter00_barks chapter01 chapter01_barks. A file whose name ends in "_barks" is checked
//                  as a barks file.
//   --runs N       Random playthroughs per story file (default 3000).
//   --seed N       Seed for the random playthroughs (default 1), so a failing run can be replayed.
//   --max-steps N  Lines plus choices one run may take before it counts as a loop (default 5000).
//   --compare md   Also compare every spoken line in a written chapter script (Docs/chapters/*.md) with
//                  the spoken lines in the Ink files given (the template is left out). Reports script
//                  lines missing from the Ink and Ink lines that aren't in the script. Lines marked
//                  "// NEW:" in the Ink are listed, not failed. Also reads the script's "Choice ids"
//                  table and checks each variable's options and its do-nothing default.
//   --transcript f Play one full run of file f with --seed and print it as readable text: lines,
//                  commands, the choices offered, the one picked, and each chNN_ variable as it's set.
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
const DEFAULT_FILES = ['chapter_template', 'chapter00', 'chapter00_barks', 'chapter01', 'chapter01_barks'];

// ---------------------------------------------------------------------------------------------------
// Arguments

function parseArgs(argv) {
  const o = { files: [], runs: 3000, seed: 1, maxSteps: 5000, compare: null, transcript: null, idleRuns: 200, barkPlays: 12 };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    const next = () => {
      if (i + 1 >= argv.length) die(`${a} needs a value`);
      return argv[++i];
    };
    if (a === '--runs') o.runs = int(next(), a);
    else if (a === '--seed') o.seed = int(next(), a);
    else if (a === '--max-steps') o.maxSteps = int(next(), a);
    else if (a === '--compare') o.compare = next();
    else if (a === '--transcript') o.transcript = next();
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
    // A roam area can carry a hint for lingering: ">>> roam market nudge=180 bark=market_lingered".
    roam: () => new RegExp(`^${ID}( (nudge|bark)=[A-Za-z0-9_.]+)*$`).test(rest) && !detailProblem(rest),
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
      reach: '>>> reach <marker>', wait: '>>> wait <seconds>', roam: '>>> roam <area> [nudge=<seconds> bark=<knot>]',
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

function checkChoicePoint(story, choices, timed, roamActive) {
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
  // Every chNN_, trust_ and fear_ variable the story knows about.
  const names = [];
  const vs = story.variablesState;
  const keys = vs._globalVariables ? [...vs._globalVariables.keys()] : Object.keys(vs);
  for (const k of keys) if (/^(ch\d\d_|trust_|fear_)/.test(k)) names.push(k);
  return names;
}

function readVar(story, name) {
  const v = story.variablesState.$(name);
  return v === undefined ? null : v;
}

// One playthrough. policy(choices, ctx) returns the index to pick.
// onEvent(e) receives {type:'line'|'choices'|'pick'|'set'|'knot', …} for transcripts.
function playOnce(story, { policy, maxSteps, watch, startPath = null, onEvent = null, reset = true }) {
  const errors = [];
  const sets = [];
  if (reset) story.ResetState();
  if (startPath) story.ChoosePathString(startPath);
  const runtimeErrors = [];
  story.onError = (msg, type) => runtimeErrors.push(`${type === 1 ? 'warning' : 'error'}: ${msg}`);
  const before = new Map(watch.map(n => [n, readVar(story, n)]));
  const diffVars = () => {
    for (const n of watch) {
      const v = readVar(story, n);
      if (v !== before.get(n)) {
        sets.push({ name: n, value: v, from: before.get(n) });
        if (onEvent) onEvent({ type: 'set', name: n, value: v });
        before.set(n, v);
      }
    }
  };
  let steps = 0, roamActive = false, pendingTimed = null, lastKnot = null, lines = 0;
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
        if (/^>>> roam\b/.test(text)) roamActive = true;
        let m;
        if ((m = text.match(/^>>> start (\S+)$/))) {
          if (ongoing.has(m[1])) errors.push(`">>> start ${m[1]}" while it's already going`);
          ongoing.add(m[1]);
        } else if ((m = text.match(/^>>> stop (\S+)$/))) {
          if (!ongoing.has(m[1])) errors.push(`">>> stop ${m[1]}" with no ">>> start ${m[1]}" before it`);
          ongoing.delete(m[1]);
        }
        diffVars(); // assignments in this step ran before its line
        if (onEvent) onEvent({ type: 'line', text, tags });
      }
      const choices = story.currentChoices;
      if (!choices.length) break;
      let timed = null;
      if (pendingTimed) {
        const tags = story.currentTags || [];
        const t = checkTags(tags, false);
        timed = { timer: t.timer, until: t.until, timeout: t.timeout };
      }
      for (const e of checkChoicePoint(story, choices, timed, roamActive)) errors.push(e);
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
  } catch (e) {
    errors.push(`run stopped: ${e && e.message ? e.message : e}`);
  }
  for (const e of runtimeErrors) errors.push(`runtime ${e}`);
  if (story.state.hasError) for (const e of story.state.currentErrors || []) errors.push(`runtime error: ${e}`);
  if (story.state.hasWarning) for (const e of story.state.currentWarnings || []) errors.push(`runtime warning: ${e}`);
  return { errors, sets, steps, lines, endVars: new Map(watch.map(n => [n, readVar(story, n)])) };
}

const randomPolicy = r => choices => Math.floor(r() * choices.length);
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

function checkStoryFile(c, opts, scriptTable) {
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

  const r = rng(opts.seed);
  const runErrors = [];
  const reached = new Map(watch.map(n => [n, new Map()]));
  const neverSet = new Map(own.map(n => [n, 0]));
  const visited = new Set();
  const heartChanges = new Set();
  const paths = namedPaths(story);
  let maxSteps = 0, totalLines = 0;
  const runOne = (policy, runIndex, record) => {
    const res = playOnce(story, { policy, maxSteps: opts.maxSteps, watch });
    for (const e of res.errors) runErrors.push({ msg: e, run: runIndex });
    const setCount = new Map();
    for (const s of res.sets) setCount.set(s.name, (setCount.get(s.name) || 0) + 1);
    for (const [n, k] of setCount) if (k > 1 && n.startsWith('ch')) runErrors.push({ msg: `${n} changed ${k} times in one run; the game logs every change, so set each choice once`, run: runIndex });
    for (const s of res.sets) {
      if (/^ch\d\d_/.test(s.name) && !own.includes(s.name)) runErrors.push({ msg: `${s.name} set by a chapter ${chapterNo} file`, run: runIndex });
      if (/^(trust|fear)_/.test(s.name)) heartChanges.add(s.name);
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
  for (let i = 0; i < opts.runs; i++) runOne(randomPolicy(r), i, true);
  const idle = new Map(own.map(n => [n, new Map()]));
  const ri = rng(opts.seed + 7919);
  for (let i = 0; i < opts.idleRuns; i++) {
    const res = runOne(idlePolicy(ri), `idle ${i}`, false);
    for (const n of own) { const v = res.endVars.get(n); idle.get(n).set(v, (idle.get(n).get(v) || 0) + 1); }
  }
  const secs = ((Date.now() - t0) / 1000).toFixed(1);

  const errs = tally(runErrors);
  if (!errs.size) note(`runs: ${opts.runs} random (seed ${opts.seed}) + ${opts.idleRuns} idle, all ended cleanly; every line and choice valid; longest run ${maxSteps} steps; ${secs}s`);
  else {
    fail(`runs: ${opts.runs} random (seed ${opts.seed}) + ${opts.idleRuns} idle; ${errs.size} distinct problem(s):`);
    for (const [msg, { count, firstRun }] of errs) console.log(`       ${msg}  [${count}×, first in run ${firstRun}]`);
  }

  // Logged choices
  const chVars = watch.filter(n => /^ch\d\d_/.test(n) && (own.includes(n) || reached.get(n).size));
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
  note(heartChanges.size ? `Heart values changed: ${[...heartChanges].join(', ')}` : 'Heart values: unchanged on every run');

  const unvisited = paths.filter(p => !visited.has(p));
  if (unvisited.length) fail(`never visited: ${unvisited.join(', ')}`);
  else note(`visited every knot and stitch (${paths.length})`);
  note(`lines played: ${totalLines} over ${opts.runs + opts.idleRuns} runs`);
  return { story, c };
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
  const res = playOnce(story, {
    policy: randomPolicy(r), maxSteps: opts.maxSteps, watch,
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
      else if (e.type === 'set' && /^(trust|fear)_/.test(e.name)) out.push(`  ~ ${e.name} = ${e.value}`);
    },
  });
  console.log(`Transcript of ${c.name}, seed ${opts.seed}`);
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

function compare(mdFile, compiled) {
  const shown = mdFile.startsWith(REPO + path.sep) ? path.relative(REPO, mdFile) : mdFile;
  console.log(`\n== compare: ${shown} ==`);
  const md = fs.readFileSync(mdFile, 'utf8');
  const script = scriptSpokenLines(md);
  const quotes = scriptQuotes(md);
  const files = compiled.filter(c => c.story && c.name !== 'chapter_template.ink');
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
  const scriptTable = opts.compare ? scriptChoiceTable(fs.readFileSync(path.resolve(opts.compare), 'utf8')) : null;
  console.log(`check_story: ${opts.files.length} file(s), ${opts.runs} runs each, seed ${opts.seed}`);
  console.log(`commands: ${CONTRACT.verbs.join(', ')}; control ${CONTRACT.controlArgs.join('/')}; cue kinds ${CONTRACT.cueKinds.join(', ')}`);
  const compiled = [];
  for (const f of opts.files) {
    const c = compileFile(resolveStoryFile(f));
    compiled.push(c);
    checkStoryFile(c, opts, scriptTable);
  }
  if (opts.compare) compare(path.resolve(opts.compare), compiled);
  console.log(failed ? '\nFAILED' : '\nOK: everything passed');
  process.exit(failed ? 1 : 0);
}

main();
