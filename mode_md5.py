from option import *
from mode import *

class m_md5(mode):
    def __init__(self):
        super().__init__(':md5', 'insert the md5 hash into the basename', option_container([
            option('-k', 'y',
                   '''
                   should the extension remain unchanged?

                   "n", "f", or "0": apply the operation to the extension too
                   "y", "t", or "1": leave the extension unchanged
                   '''),
            option('-o', 'n',
                   '''
                   print the process result?

                   "n", "f", or "0": not print
                   "y", "t", or "1": print the process result
                   '''),
            option('-u', 'n', 
                   '''
                   should the md5 hash use uppercase letters?

                   "n", "f", or "0": use lowercase letters
                   "y", "t", or "1": use uppercase letters
                    '''), 
            option('-ins', r'^[\s\S]*$',
                   '''
                   regular expression that matches the text to replace or insert around.
                   '''), 
            option('-ins-p', 'replace',
                   '''
                   where to insert the md5 hash.

                   "replace" or "0": replace the match specified by -ins.
                   "front" or "1": insert the hash before the match specified by -ins.
                   "back" or "2": insert the hash after the match specified by -ins.
                   '''), 
            option('-ins-c', '-1',
                   '''
                   maximum number of insertions per path.
                   a negative or invalid value means all matches will be processed.
                   '''), 
        ]))

    def run_mode_internal(self, src_paths:[[str]], processed_paths:[[str]], args:{str:[str]}):
        import hashlib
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

        keep_ext = str(option_value('-k', 'y')).lower() not in ('n', '0', 'f')
        print_to_screen = str(option_value('-o', 'n')).lower() in ('y', '1', 't')
        uppercase = str(option_value('-u', 'n')).lower() in ('y', '1', 't')
        insert_value = str(option_value('-ins-p', 'replace')).lower()
        insert_aliases = {
            'replace': 0, '0': 0,
            'front': 1, '1': 1,
            'back': 2, '2': 2,
        }
        insert_position = insert_aliases.get(insert_value, 0)
        match_limit = int_option('-ins-c', -1)

        try:
            pattern = re.compile(option_value('-ins', r'^[\s\S]*$'))
        except re.error as error:
            raise ValueError('invalid regular expression for -ins: {0}'.format(error)) from error

        result = []
        for src_path_group, processed_path_group in zip(src_paths, processed_paths):
            result_group = []
            for src_path, path in zip(src_path_group, processed_path_group):
                dirname = p.dirname(path)
                basename = p.basename(path)
                if keep_ext:
                    name, ext = p.splitext(basename)
                else:
                    name, ext = basename, ''

                digest = hashlib.md5()
                with open(src_path, 'rb') as file:
                    for chunk in iter(lambda: file.read(1024 * 1024), b''):
                        digest.update(chunk)
                md5_value = digest.hexdigest()
                if uppercase:
                    md5_value = md5_value.upper()

                match_count = 0

                def replace_match(match):
                    nonlocal match_count
                    if match_limit >= 0 and match_count >= match_limit:
                        return match.group(0)

                    matched_text = match.group(0)
                    if insert_position == 0:
                        replacement = md5_value
                    elif insert_position == 1:
                        replacement = md5_value + matched_text
                    else:
                        replacement = matched_text + md5_value

                    match_count += 1
                    return replacement

                new_name = pattern.sub(replace_match, name)
                dest = p.join(dirname, new_name + ext)
                result_group.append(dest)

                if print_to_screen:
                    print(path, '->', dest)

            result.append(result_group)

        return result
            
