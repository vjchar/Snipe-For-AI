# ChatGLT character (work in progress, paused)

Earlier prototype of the "ChatGLT" parody AI character, built on the CC0 MakeHuman base mesh with custom skin
weights, R15-named bones and the actions TalkIdle / Walk / Hit. **Paused and not working:** the last run failed with
`KeyError: 'hair'` (`add_bump(M["hair"])` runs before `M["hair"]` is defined in `build_chatglt.py`).
The MakeHuman data (base.obj + targets) is not committed. These scripts expect it in a local `dl/` folder.
Characters are outside Phase 01 (world creation).
