from option import *
from mode import *


class m_replace(mode):
    def __init__(self):
        super().__init__(':replace', 'replace text in the basename', option_container([
            option('-k', 'y',
                   '''
                   should the extension remain unchanged?

                   "n", "f", or "0": apply the replacement to the extension too
                   "y", "t", or "1": leave the extension unchanged
                   '''),
            option('-old', '',
                   '''
                   regular expression that matches the text to replace.
                   '''),
            option('-new', '',
                   '''
                   text to use as the replacement. regular-expression group references are supported.
                   '''),
            option('-c', '-1',
                   '''
                   maximum number of replacements per path.
                   positive values set a limit, zero disables replacement, and negative values replace all matches.
                   '''),
            option('-o', 'n',
                   '''
                   print the process result?

                   "n", "f", or "0": not print
                   "y", "t", or "1": print the process result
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

        keep_ext = str(option_value('-k', 'y')).lower() not in ('n', '0', 'f')
        pattern_value = str(option_value('-old', ''))
        new = str(option_value('-new', ''))
        try:
            pattern = re.compile(pattern_value)
        except re.error as error:
            raise ValueError('invalid regular expression for -old: {0}'.format(error)) from error

        try:
            match_limit = int(option_value('-c', '-1'))
        except (TypeError, ValueError) as error:
            raise ValueError('-c must be an integer.') from error

        print_to_screen = str(option_value('-o', 'n')).lower() in ('y', '1', 't')

        result = []
        for path_group in processed_paths:
            result_group = []
            for path in path_group:
                dirname = p.dirname(path)
                basename = p.basename(path)
                if keep_ext:
                    name, ext = p.splitext(basename)
                else:
                    name, ext = basename, ''

                if match_limit == 0:
                    new_name = name
                else:
                    new_name = pattern.sub(new, name, count=max(match_limit, 0))
                dest = p.join(dirname, new_name + ext)
                result_group.append(dest)

                if print_to_screen:
                    print(path, '->', dest)

            result.append(result_group)

        return result
