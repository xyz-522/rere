from optiondef import optiondef, optiondef_container
from modedef import modedef, modedef_container

class m_help(modedef):
    def __init__(self, global_op_container:optiondef_container, m_container:mode_container):
        super().__init__('help', 'show helps', {})
        self.global_op_container = global_op_container
        self.m_container = m_container

    def run_mode_internal(self, args:{str:[str]}):
        self.print_mode_info(self, args)
        
        print('useage: rere <mode> [options]')
        print('if mode not accept an option, that option will be ignored')
        print()

        # modes 
        print('Modes:\n')
        for mode in self.m_container.modes:
            print(mode.mode + ': ' + mode.desc)
        print()

        # options
        print('Options:\n')

        # global options 
        print('global options:\n')
        if len(self.global_op_container.options) == 0:
            print('no global options')
        else:
            for opt in self.global_op_container.options:
                print(opt + ': default is ' + '"' + opt.default + '"\n' + opt.desc)
        print()

        # mode options
        for mode in self.m_container.modes:
            print(mode.mode + ' mode options:\n')
            if len(mode.options.options) == 0:
                print('this mode has no options')
                continue
            for opt in mode.options.options:
                print(opt + ': default is ' + '"' + opt.default + '"\n' + opt.desc)

        self.print_mode_end(self)

    
