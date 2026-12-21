"""Registry of every activity builder. Add new builders here (and in data/activity_library.py)."""

from core import templates_literacy as lit
from core import templates_motor_creative as mot
from core import templates_numeracy as num
from core import templates_visual as vis

BUILDERS = {
    "count_objects": num.count_objects, "count_choose": num.count_choose, "number_trace": num.number_trace,
    "number_match": num.number_match, "number_find": num.number_find, "more_less": num.more_less,
    "number_seq": num.number_seq, "connect_dots": num.connect_dots, "addition": num.addition,
    "subtraction": num.subtraction, "number_pattern": num.number_pattern, "shape_find": num.shape_find,
    "shape_count": num.shape_count, "shape_match": num.shape_match, "shape_trace": num.shape_trace,
    "pattern_complete": num.pattern_complete, "sort_count": num.sort_count, "cut_paste": num.cut_paste,
    "size_compare": num.size_compare, "measure_compare": num.measure_compare, "size_order": num.size_order,
    "alphabet_find": lit.alphabet_find, "alphabet_seq": lit.alphabet_seq, "case_match": lit.case_match,
    "letter_trace": lit.letter_trace, "beginning_sound": lit.beginning_sound, "picture_word": lit.picture_word,
    "vocab_choice": lit.vocab_choice, "word_find": lit.word_find, "missing_letter": lit.missing_letter,
    "rhyme": lit.rhyme,
    "line_trace": mot.line_trace, "path_follow": mot.path_follow, "lane_draw": mot.lane_draw,
    "picture_match": vis.picture_match, "spot_diff": vis.spot_diff, "odd_one_out": vis.odd_one_out,
    "maze": vis.maze, "clue_match": vis.clue_match,
    "draw_complete": mot.draw_complete, "colour_by_rule": mot.colour_by_rule,
    "finish_picture": mot.finish_picture, "create_pattern": mot.create_pattern, "story_end": mot.story_end,
    "creative_numletter": mot.creative_numletter,
}
