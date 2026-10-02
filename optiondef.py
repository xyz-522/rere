class optiondef():
    def __init__(self, op:str, default:str, desc:str=''):
        self.op = op
        self.default = default
        self.desc = desc

class optiondef_container():
    def __init__(self, options:[optiondef]):
        self.options = { o.op:o for o in options }

    def get(self, op:str)->optiondef:
        return self.options.get(op)

    def get_default(self, op:str)->str:
        return self.options.get(op).default

    def get_desc(self, op:str)->str:
        return self.options.get(op).desc        
