from option import *
from mode import *


class m_align(mode):
    def __init__(self):
        super().__init__(':align', 'align basenames by inserting padding characters', option_container([
            option('-len', '-1',
                   '''
                   target basename length.
                   a negative value uses the longest name in each path group.
                   zero is a valid length.
                   '''),
            option('-k', 'y',
                   '''
                   should the extension remain unchanged?

                   "n", "f", or "0": include the extension in the alignment
                   "y", "t", or "1": align the name and leave the extension unchanged
                   '''),
            option('-ch', '0',
                   '''
                   single character used to pad basenames.
                   '''),
            option('-ins', '^',
                   '''
                   regular expression that locates where to insert padding.
                   by default, it matches the start of the basename.
                   only the first match is used.
                   '''),
            option('-ins-p', 'front',
                   '''
                   where to insert padding relative to the regex match.

                   "replace" or "0": replace the match with padding.
                   "front" or "1": insert padding before the match.
                   "back" or "2": insert padding after the match.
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

        try:
            target_length = int(option_value('-len', '0'))
        except (TypeError, ValueError) as error:
            raise ValueError('-len must be an integer.') from error
        keep_ext = str(option_value('-k', 'y')).lower() not in ('n', '0', 'f')

        padding_char = str(option_value('-ch', '0'))
        if len(padding_char) != 1:
            raise ValueError('-ch must be exactly one character.')

        insert_value = str(option_value('-ins-p', 'front')).lower()
        insert_aliases = {
            'replace': 0, '0': 0,
            'front': 1, '1': 1,
            'back': 2, '2': 2,
        }
        insert_position = insert_aliases.get(insert_value, 1)
        print_to_screen = str(option_value('-o', 'n')).lower() in ('y', '1', 't')

        try:
            pattern = re.compile(option_value('-ins', '^'))
        except re.error as error:
            raise ValueError('invalid regular expression for -ins: {0}'.format(error)) from error

        result = []
        for path_group in processed_paths:
            group_target_length = target_length
            if group_target_length < 0:
                group_target_length = max(
                    (
                        len(p.splitext(p.basename(path))[0] if keep_ext else p.basename(path))
                        for path in path_group
                    ),
                    default=0,
                )

            result_group = []
            for path in path_group:
                dirname = p.dirname(path)
                basename = p.basename(path)
                if keep_ext:
                    name, ext = p.splitext(basename)
                else:
                    name, ext = basename, ''
                name_length = len(name)

                if name_length > group_target_length:
                    dest = path
                elif name_length == group_target_length:
                    dest = path
                else:
                    match = pattern.search(name)
                    if match is None:
                        dest = path
                    else:
                        start, end = match.span()
                        if insert_position == 0:
                            padding_length = group_target_length - (name_length - (end - start))
                            padding = padding_char * padding_length
                            new_name = name[:start] + padding + name[end:]
                        else:
                            padding_length = group_target_length - name_length
                            padding = padding_char * padding_length
                            if insert_position == 1:
                                new_name = name[:start] + padding + name[start:]
                            else:
                                new_name = name[:end] + padding + name[end:]
                        dest = p.join(dirname, new_name + ext)

                result_group.append(dest)
                if print_to_screen:
                    print(path, '->', dest)

            result.append(result_group)

        return result
