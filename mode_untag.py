from option import *
from mode import *


class m_untag(mode):
    def __init__(self):
        super().__init__(':untag', 'remove tags from basenames', option_container([
            option('-k', 'y',
                   '''
                   should the extension remain unchanged?

                   "n", "f", or "0": include the extension when matching tags
                   "y", "t", or "1": leave the extension unchanged
                   '''),
            option('-t', '',
                   '''
                   tags to remove. multiple values are accepted.
                   empty tags are allowed.
                   '''),
            option('-ssep', '__',
                   '''
                   separator between the basename and the tag section.
                   '''),
            option('-tsep', '_',
                   '''
                   separator between individual tags.
                   '''),
            option('-ic', 'n',
                   '''
                   should tag matching be case-insensitive?

                   "n", "f", or "0": match case-sensitively
                   "y", "t", or "1": match case-insensitively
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

        def option_value(name, default):
            values = args.get(name, [])
            if values:
                return values[-1]
            if name in self.options.options:
                return self.options.get_default(name)
            return default

        tags_to_remove = args.get('-t', [])
        keep_ext = str(option_value('-k', 'y')).lower() not in ('n', '0', 'f')
        section_separator = str(option_value('-ssep', '__'))
        tag_separator = str(option_value('-tsep', '_'))
        if not section_separator or not tag_separator:
            raise ValueError('the tag-section and tag separators must not be empty.')
        ignore_case = str(option_value('-ic', 'n')).lower() in ('y', '1', 't')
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
                base_name, separator, tag_section = name.partition(section_separator)

                if not separator:
                    new_name = name
                else:
                    tags = tag_section.split(tag_separator)
                    if ignore_case:
                        removal_keys = {tag.casefold() for tag in tags_to_remove}
                        remaining_tags = [tag for tag in tags if tag.casefold() not in removal_keys]
                    else:
                        removal_keys = set(tags_to_remove)
                        remaining_tags = [tag for tag in tags if tag not in removal_keys]

                    if remaining_tags:
                        new_name = base_name + section_separator + tag_separator.join(remaining_tags)
                    else:
                        new_name = base_name

                dest = p.join(dirname, new_name + ext)
                result_group.append(dest)

                if print_to_screen:
                    print(path, '->', dest)

            result.append(result_group)

        return result
