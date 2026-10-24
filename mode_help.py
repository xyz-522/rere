from option import *
from mode import *
import weakref

class m_help(mode):
    def __init__(self, global_options:option_container, modes:mode_container):
        super().__init__(':help', 'show this helps', option_container([]))
        self.global_options = global_options
        self.modes = modes

    def run_mode_internal(self, src_paths:[[str]], processed_paths:[[str]], args:{str:[str]}):
        print('usage: rere [global options] [mode] [mode options]')
        print('paths that do not exist will be ignored.')
        print('options not supported by a mode will be ignored.')
        print('mode names, option names, and enumerated option values are case-insensitive.')
        print('use lowercase when defining mode names and option names.')
        print('confirmation prompts require the exact uppercase YES.')
        print()
        print()

        # global options 
        print('global options:\n')
        if len(self.global_options.options) == 0:
            print('no global options.')
        else:
            print(self.global_options)

        print()

        print('available modes:\n')
        print(self.modes)

        return processed_paths
