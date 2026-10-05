from option import *
from mode import *
import weakref

class m_help(mode):
    def __init__(self, global_options:option_container, modes:mode_container):
        super().__init__(':help', 'show this helps', option_container([]))
        self.global_options = global_options
        self.modes = modes

    def run_mode_internal(self, paths:[[str]], args:{str:[str]}):
        print('useage: rere [GLOBAL OPTIONS] [MODE] [MODE OPTIONS]')
        print('if mode not accept an option, that option will be ignored.')
        print()

        # global options 
        print('global options:\n')
        if len(self.global_options.options) == 0:
            print('no global options.')
        else:
            print(self.global_options)

        print('modes:\n')

        print(self.modes)

def test():
    inst = m_help(
        option_container([
            option('-r', '', 'asdasd'), 
            option('-t', '', 'asdasd'), 
            option('-y', '', 'asdasd'), 
            option('-u', '', 'asdasd'), 
        ]),
        mode_container([
        ]))

    t = mode_container([inst])
    inst.modes = weakref.proxy(t)

    inst.run_mode([[]], {})

test()
