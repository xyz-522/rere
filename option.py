class option():
    def __init__(self, op:str, default:str, desc:str=''):
        self.op = op
        self.default = default
        self.desc = desc

    def __str__(self):
        return self.op + ': default value is "' + self.default + '"\n\n' + self.desc + '\n'

class option_container():
    def __init__(self, options:[option]):
        self.options = { o.op:o for o in options }

    def __str__(self):
        if not self.options:
            return 'no options.\n'
        
        result = ''
        for o in self.options.values():
            result = result + str(o) + '\n'

        result = result.rstrip() + "\n"
        return result 

    def get(self, op:str)->option:
        return self.options.get(op)

    def get_default(self, op:str)->str:
        return self.options.get(op).default

    def get_desc(self, op:str)->str:
        return self.options.get(op).desc        
