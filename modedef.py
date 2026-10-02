from optiondef import optiondef, optiondef_container

class modedef():
    def __init__(self, mode:str, desc:str, options:[optiondef]):
        self.mode = mode
        self.desc = desc
        self.options = optiondef_container(options)

    def print_mode_info(self, args):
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
        
        print('MODE ARGS: ')
        for opt, val in accepted_args.items():
            print(opt + ': ' + str(val))
        # print('IGNORED ARGS: ')
        # for opt, val in ignored_args.items():
        #     print(opt + ': ' + str(val))

        print()

    def print_mode_end(self):
        print('=== END MODE {0} ==='.format(self.mode.upper()))

    def run_mode(self, args:{str:[str]}):
        print_mode_info(self, args)
        run_mode_internal(self, args)
        print_mode_end(self)

    def run_mode_internal(self, args:{str:[str]}):
        pass 

class modedef_container():
    def __init__(self, modes:[modedef]):
        self.modes = { m.mode:m for m in modes }

    def get(self, m):
        return self.modes.get(m)
