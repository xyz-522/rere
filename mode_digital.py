from option import *
from mode import *
import weakref

class m_digital(mode):
    def __init__(self):
        super().__init__(':digital', 'insert digital into basename', option_container([
            option('-k', 'y',
                   '''
                   should keep the extension of basename?

                   "n" or "0": apply the digital operation to the extension
                   "y" or "1": keep the extension unchanged
                   '''),
            option('-o', 'n',
                   '''
                   print the process result?

                   "n" or "0": not print
                   "y" or "1": print the process result
                   '''),
            option('-sn', '0',
                   '''
                   a int number.
                   the start number when auto increment. 
                   '''),
            option('-inc', 'path-only',
                   '''
                   increase method of the digital. 
                   the digital can increase per path or regx match, see below.

                   "n" or "0": use -sn as path and match digital, no increase.
                   "match-only" or "1": use -sn as path digital, then increase per match based on path digital.
                   "path-only" or "2": increase the digital per path, and use the path digital as match digital.
                   "path-and-match" or "3": increase the digital per path, then increase per match based on path digital.
                   "match-only-overall" or "4": ignore path digital, increase the digital per match over all paths.
                   '''), 
            option('-inc-ps', '1',
                   '''
                   increase step per path.
                   '''), 
            option('-inc-ms', '1',
                   '''
                   increase step per match.
                   '''), 
            option('-ins', r'^[\s\S]*$',
                   '''
                   a regular expression matching the text to replace or insert around.
                   '''), 
            option('-ins-p', 'replace',
                   '''
                   where to insert the digital.

                   "replace" or "0": replace the match specified by -ins.
                   "front" or "1": insert the digital before the match specified by -ins.
                   "back" or "2": insert the digital after the match specified by -ins.
                   '''), 
            option('-ins-c', '-1',
                   '''
                   the max count to insert for every path.
                   a int number, negative or invalid value means insert to all matches.
                   '''), 
        ]))

    def run_mode_internal(self, src_paths:[[str]], processed_paths:[[str]], args:{str:[str]}):
        import os.path as p
        import re

        def option_value(name, default):
            values = args.get(name, [])
            if values:
                return values[-1]
            if name in self.options.options:
                return self.options.get_default(name)
            return default

        def int_option(name, default):
            try:
                return int(option_value(name, str(default)))
            except (TypeError, ValueError):
                return default

        start_digital = int_option('-sn', 0)
        increment_value = str(option_value('-inc', 'path-only')).lower()
        increment_aliases = {
            'n': 0, '0': 0,
            'match-only': 1, '1': 1,
            'path-only': 2, '2': 2,
            'path-and-match': 3, 'match-and-path': 3, '3': 3,
            'match-only-overall': 4, '4': 4,
        }
        increment_mode = increment_aliases.get(increment_value, 2)
        path_step = int_option('-inc-ps', 1)
        match_step = int_option('-inc-ms', 1)

        insert_value = str(option_value('-ins-p', 'replace')).lower()
        insert_aliases = {
            'replace': 0, '0': 0,
            'front': 1, '1': 1,
            'back': 2, '2': 2,
        }
        insert_position = insert_aliases.get(insert_value, 0)
        match_limit = int_option('-ins-c', -1)
        keep_ext = str(option_value('-k', 'y')).lower() not in ('n', '0')
        print_to_screen = str(option_value('-o', 'n')).lower() in ('y', '1')

        try:
            pattern = re.compile(option_value('-ins', '1'))
        except re.error as error:
            raise ValueError('invalid -ins regular expression: {0}'.format(error)) from error

        global_match_digital = start_digital
        result = []
        for path_group in processed_paths:
            path_digital = start_digital
            result_group = []
            for path in path_group:
                dirname = p.dirname(path)
                basename = p.basename(path)
                if keep_ext:
                    name, ext = p.splitext(basename)
                else:
                    name, ext = basename, ''

                if increment_mode in (0, 1):
                    match_digital = start_digital
                elif increment_mode in (2, 3):
                    match_digital = path_digital
                else:
                    match_digital = global_match_digital

                match_count = 0

                def replace_match(match):
                    nonlocal match_count, match_digital, global_match_digital
                    if match_limit >= 0 and match_count >= match_limit:
                        return match.group(0)

                    matched_text = match.group(0)
                    digital = str(global_match_digital if increment_mode == 4 else match_digital)
                    if insert_position == 0:
                        replacement = digital
                    elif insert_position == 1:
                        replacement = digital + matched_text
                    else:
                        replacement = matched_text + digital

                    match_count += 1
                    if increment_mode in (1, 3):
                        match_digital += match_step
                    elif increment_mode == 4:
                        global_match_digital += match_step
                    return replacement

                new_name = pattern.sub(replace_match, name)
                dest = p.join(dirname, new_name + ext)
                result_group.append(dest)

                if print_to_screen:
                    print(path, '->', dest)

                if increment_mode in (2, 3):
                    path_digital += path_step

            result.append(result_group)

        return result
