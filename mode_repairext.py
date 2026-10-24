from option import *
from mode import *


class m_repairext(mode):
    def __init__(self):
        super().__init__(':repairext', 'repair file extensions from file contents', option_container([
            option('-u', 'n',
                   '''
                   should the extension use uppercase letters?

                   "n", "f", or "0": use lowercase letters
                   "y", "t", or "1": use uppercase letters
                   '''),
            option('-ie', 'y',
                   '''
                   should files that already have an extension be skipped?

                   "n", "f", or "0": repair the extension even if one is present
                   "y", "t", or "1": skip files that already have an extension
                   '''),
            option('-o', 'n',
                   '''
                   print the process result?

                   "n", "f", or "0": not print
                   "y", "t", or "1": print the process result
                   '''),
            option('-d', '',
                   '''
                   default extension to use when the file type cannot be identified.
                   the leading dot is optional.

                   if the file type cannot be identified and this option is not set, the original extension will be kept.
                   '''),
        ]))

    def run_mode_internal(self, src_paths:[[str]], processed_paths:[[str]], args:{str:[str]}):
        import os.path as p
        import filetype

        def option_value(name, default):
            values = args.get(name, [])
            if values:
                return values[-1]
            if name in self.options.options:
                return self.options.get_default(name)
            return default

        uppercase = str(option_value('-u', 'n')).lower() in ('y', '1', 't')
        ignore_existing = str(option_value('-ie', 'y')).lower() not in ('n', '0', 'f')
        print_to_screen = str(option_value('-o', 'n')).lower() in ('y', '1', 't')
        default_ext = str(option_value('-d', '')).strip().lstrip('.')
        if uppercase:
            default_ext = default_ext.upper()

        result = []
        for src_path_group, processed_path_group in zip(src_paths, processed_paths):
            result_group = []
            for src_path, path in zip(src_path_group, processed_path_group):
                dirname = p.dirname(path)
                basename = p.basename(path)
                name, ext = p.splitext(basename)

                if ignore_existing and ext:
                    dest = path
                else:
                    guess = filetype.guess(src_path)
                    new_ext = guess.extension if guess else default_ext
                    if uppercase:
                        new_ext = new_ext.upper()
                    dest = p.join(dirname, name + '.' + new_ext) if new_ext else path

                result_group.append(dest)
                if print_to_screen:
                    print(basename, '->', p.basename(dest))

            result.append(result_group)

        return result
