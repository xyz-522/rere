from option import *

class mode():
    def __init__(self, mode:str, desc:str, options:option_container):
        self.mode = mode
        self.desc = desc
        self.options = options

    def __str__(self):
        return '"' + self.mode + '" mode: ' + self.desc + '\n\n' + (str(self.options) if self.options.options else '        this mode has no options.\n')

    def print_mode_start(self, args):
        print('=== MODE {0} ==='.format(self.mode.upper()))

        accepted_args = {}
        ignored_args = {}

        for opt, val in args.items():
            if opt == 'mode': # skip mode
                continue
            if opt in self.options.options:
                accepted_args[opt] = val
            else:
                ignored_args[opt] = val 
        
        print('ACCEPTED ARGS: ')
        for opt, val in accepted_args.items():
            print(opt + ': ' + str(val))
        print('IGNORED ARGS: ')
        for opt, val in ignored_args.items():
            print(opt + ': ' + str(val))

        print()

    def print_mode_end(self):
        print('=== END MODE {0} ===\n'.format(self.mode.upper()))

    def run_mode(self, src_paths:[[str]], processed_paths:[[str]], args:{str:[str]}):
        normalized_args = {}
        for opt, values in args.items():
            normalized_args.setdefault(opt.lower(), []).extend(values)
        args = normalized_args
        self.print_mode_start(args)
        result = self.run_mode_internal(src_paths, processed_paths, args)
        self.print_mode_end()
        
        return result

    def run_mode_internal(self, src_paths:[[str]], processed_paths:[[str]], args:{str:[str]}):
        return processed_paths

class mode_container():
    def __init__(self, modes:[mode]):
        self.modes = { m.mode.lower():m for m in modes }

    def __str__(self):
        if not self.modes:
            return 'no modes.'
        
        return '\n\n'.join([str(m) for m in self.modes.values()])

    def get(self, m):
        return self.modes.get(m.lower())

    def try_run_mode(self, m:str, src_paths:[[str]], processed_paths:[[str]], args:{str:[str]}, on_mode_not_found=None):
        inst = self.get(m)
        if inst:
            return inst.run_mode(src_paths, processed_paths, args)
        elif on_mode_not_found:
            return on_mode_not_found(src_paths, processed_paths, args)
        
        
        
