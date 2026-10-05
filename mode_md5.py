from option import *
from mode import *
import weakref

class m_title(mode):
    def __init__(self):
        super().__init__(':md5', 'insert md5 value into basename', option_container([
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
            option('-u', 'n', 
                   '''
                   use upper case as md5 value?

                   "n" or "0": use lower case as md5 value               
                   "y" or "1": use upper case as md5 value
                    '''), 
            option('-ins', r'^[\s\S]*$',
                   '''
                   a regular expression matching the text to replace or insert around.
                   '''), 
            option('-ins-p', 'replace',
                   '''
                   where to insert the md5 value.

                   "replace" or "0": replace the match specified by -ins.
                   "front" or "1": insert the md5 value before the match specified by -ins.
                   "back" or "2": insert the md5 value after the match specified by -ins.
                   '''), 
            option('-ins-c', '-1',
                   '''
                   the max count to insert for every path.
                   a int number, negative or invalid value means insert to all matches.
                   '''), 
        ]))

    def run_mode_internal(self, paths:[[str]], args:{str:[str]}):
        pass
            
