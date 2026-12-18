# Story

Each chapter is one Ink file (`chapter01.ink`, `chapter02.ink`, ...). Shared variables live in `globals.ink`. Start a new chapter from `chapter_template.ink`.

Unreal reads these files through the [Inkpot](https://github.com/The-Chinese-Room/Inkpot) plugin from The Chinese Room. Inkpot is C++ source that goes in `Plugins/Inkpot/` and compiles with the project. Check that it builds against Unreal 5.9 before writing a lot of story.

You can test a chapter without Unreal in [Inky](https://github.com/inkle/inky), inkle's free Ink editor.
