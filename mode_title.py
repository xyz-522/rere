from option import *
from mode import *
import weakref

class m_title(mode):
    def __init__(self):
        super().__init__(':title', 'convert the basename to title case', option_container([
            option('-k', 'y',
                   '''
                   should the extension remain unchanged?

                   "n", "f", or "0": convert the extension to title case too
                   "y", "t", or "1": leave the extension unchanged
                   '''),
            option('-o', 'n',
                   '''
                   print the process result?

                   "n", "f", or "0": not print
                   "y", "t", or "1": print the process result
                   ''')
        ]))

    def run_mode_internal(self, src_paths:[[str]], processed_paths:[[str]], args:{str:[str]}):
        import os.path as p

        keep_ext = args['-k'] if '-k' in args else []
        keep_ext = keep_ext[-1] if keep_ext else self.options.get_default('-k')
        keep_ext = keep_ext.lower() not in ('n', '0', 'f')
        
        print_to_screen = args['-o'] if '-o' in args else []
        print_to_screen = print_to_screen[-1] if print_to_screen else self.options.get_default('-o')
        print_to_screen = print_to_screen.lower() in ('y', '1', 't')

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
            
