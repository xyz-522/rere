from option import *
from mode import *


class m_tag(mode):
    def __init__(self):
        super().__init__(':tag', 'add tags to basenames', option_container([
            option('-k', 'y',
                   '''
                   should the extension remain unchanged?

                   "n", "f", or "0": include the extension when processing tags
                   "y", "t", or "1": leave the extension unchanged
                   '''),
            option('-t', '',
                   '''
                   tags to add. multiple values are accepted.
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

        tags_to_add = args.get('-t', [])
        keep_ext = str(option_value('-k', 'y')).lower() not in ('n', '0', 'f')
        section_separator = str(option_value('-ssep', '__'))
        tag_separator = str(option_value('-tsep', '_'))
        if not section_separator or not tag_separator:
            raise ValueError('the tag-section and tag separators must not be empty.')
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
                tags = tag_section.split(tag_separator) if separator else []

                unique_tags = []
                for tag in tags + tags_to_add:
                    if tag not in unique_tags:
                        unique_tags.append(tag)

                if not separator and not tags_to_add:
                    new_name = name
                else:
                    new_name = base_name + section_separator + tag_separator.join(unique_tags)
                dest = p.join(dirname, new_name + ext)
                result_group.append(dest)

                if print_to_screen:
                    print(path, '->', dest)

            result.append(result_group)

        return result
