from option import *
from mode import *


class m_prefix(mode):
    def __init__(self):
        super().__init__(':prefix', 'add prefix to basename', option_container([
            option('-o', 'n',
                   '''
                   print the process result?

                   "n", "f", or "0": not print
                   "y", "t", or "1": print the process result
                   '''),
            option('-pre', '',
                   '''
                   prefix to add to the basename.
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

        prefix = str(option_value('-pre', ''))
        print_to_screen = str(option_value('-o', 'n')).lower() in ('y', '1', 't')

        result = []
        for path_group in processed_paths:
            result_group = []
            for path in path_group:
                dirname = p.dirname(path)
                basename = p.basename(path)
                dest = p.join(dirname, prefix + basename)
                result_group.append(dest)

                if print_to_screen:
                    print(path, '->', dest)

            result.append(result_group)

        return result
