from option import *
from mode import *


class m_suffix(mode):
    def __init__(self):
        super().__init__(':suffix', 'add a suffix to the basename', option_container([
            option('-k', 'y',
                   '''
                   should the extension remain unchanged?

                   "n", "f", or "0": append the suffix after the extension
                   "y", "t", or "1": leave the extension unchanged
                   '''),
            option('-o', 'n',
                   '''
                   print the process result?

                   "n", "f", or "0": not print
                   "y", "t", or "1": print the process result
                   '''),
            option('-suf', '',
                   '''
                   suffix to add to the basename.
                   '''),
        ]))

    def run_mode_internal(self, src_paths:[[str]], processed_paths:[[str]], args:{str:[str]}):
        import os.path as p

        def option_value(name, default):
            values = args.get(name, [])
            if values:
                return values[-1]
            if name in self.options.options:
                return self.options.get_default(name)
            return default

        suffix = str(option_value('-suf', ''))
        keep_ext = str(option_value('-k', 'y')).lower() not in ('n', '0', 'f')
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

                dest = p.join(dirname, name + suffix + ext)
                result_group.append(dest)

                if print_to_screen:
                    print(path, '->', dest)

            result.append(result_group)

        return result
