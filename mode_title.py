from option import *
from mode import *
import weakref

class m_title(mode):
    def __init__(self):
        super().__init__(':title', 'transform basename into title format', option_container([
            option('-k', 'y',
                   '''
                   should keep the extension of basename?

                   "n" or "0": apply the title format on extension
                   "y" or "1": keep extension unchanged on apply the title format 
                   '''),
            option('-o', 'n',
                   '''
                   print the process result?

                   "n" or "0": not print
                   "y" or "1": print the process result
                   ''')
        ]))

    def run_mode_internal(self, src_paths:[[str]], processed_paths:[[str]], args:{str:[str]}):
        import os.path as p

        keep_ext = args['-k'] if '-k' in args else []
        keep_ext = keep_ext[-1] if keep_ext else self.options.get_default('-k')
        keep_ext = (keep_ext != 'n' and keep_ext != '0')
        
        print_to_screen = args['-o'] if '-o' in args else []
        print_to_screen = print_to_screen[-1] if print_to_screen else self.options.get_default('-o')
        print_to_screen = print_to_screen == 'y' or print_to_screen == '1'

        def process_path(path:str):
            dirname = p.dirname(path)
            basename = p.basename(path)
            
            (name, ext) = p.splitext(basename) if keep_ext else (basename, '')
            dest = p.join(dirname, name.title() + ext)
            
            if print_to_screen:
                print(path, '->', dest)

            return dest
        
        result = []
        for l in processed_paths:
            result.append([process_path(p) for p in l])

        return result 
            
