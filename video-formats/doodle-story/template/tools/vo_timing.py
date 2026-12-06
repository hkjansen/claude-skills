# Recorded voice-over timing (fill in after Jansen records assets/vo/sN.m4a; leave VO = {} until then).
# Per scene:
#   vo:      clip length in seconds (ffprobe)
#   tail:    hold after the voice ends (0.6–1.3)
#   anchors: scene-local time each DESIGN cue C[i] is actually spoken (one per narration line in build.py,
#            same order as the scene code uses them; must increase)
#   caps:    (start, text, hidden) in SPOKEN order with the SCRIPTED wording; each runs until the next starts.
#            Split a long line into its caption parts here (the part boundaries come from the token timings).
# Scenes missing from VO keep their design length and get no captions (e.g. a silent sources card).
VO = {
    # "s0": {"vo": 9.792, "tail": 0.6, "anchors": [0.0, 4.6, 7.4], "caps": [
    #     (0.4, "路透社透露", False), (2.0, "麥當勞巨無霸價格全美不一：", False),
    #     (4.6, "「你這一區的顧客，願意付多少？」", True), (7.4, "原來背後，有 AI 在出主意。", False)]},
}
