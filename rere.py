option_list = [
    '-p', '-r', '-m', '-i', '-s', '-d', # global options 
    '-k', '-o', # GENERAL mode options
    '-dsn', '-di', '-dim', '-dic' # digital mode options 
]

option_namespace = {
    '-p': 'GLOBAL',
    '-r': 'GLOBAL',
    '-m': 'GLOBAL',
    '-i': 'GLOBAL',
    '-s': 'GLOBAL',
    '-d': 'GLOBAL',
    '-k': '* MODE',
    '-o': '* MODE',
    '-dsn': 'DIGITAL MODE',
    '-di': 'DIGITAL MODE',
    '-dim': 'DIGITAL MODE',
    '-dic': 'DIGITAL MODE',
}

option_descriptions = {
    '-dic':
    '''
    the max match count to insert or replace.
    negative number or invalid value means all of the matches.
    ''', 
    '-dim':
    '''
    can be 0, 1 or 2.
    0: replace the match specified by -di.
    1: insert BEFORE the match specified by -di.
    2: insert AFTER the matxh specified by -di.
    ''', 
    '-di':
    '''
    a regx.
    where the digital to insert or replace.
    ''', 
    '-dsn':
    '''
    start digital when auto increment. 
    ''', 
    '-s':
    '''
    sort method, can be 0 or 1.
    0: sort ascending
    1: sort descending
    ''', 
    '-p':
    '''
    the path to modify.
    any non-exist path will be ignored. 
    can be specified multiple times, like
    -p path/to/file.jpg -p path/to/dir
    or
    -p path/to/file.jpg path/to/dir
    ''',
    '-r':
    '''
    can be 0, 1, or 2.
    0: if path is a dir, only rename the dir itself, won't recurse into subpaths
    1: if path is a dir, will recurse into child paths of this dir, but not into grandchild paths
    2: if path is a dir, will recurse into all child paths of this dir
    ''',
    '-m':
    '''
    merge differt path. can be 0 or 1.
    0: do not merge different paths
    1: merge differed paths

    for example you have follow paths:
    a/file1.ext
    a/file2.ext
    b/file3.ext
    b/file4.ext
    b/file5.ext
    and apply the digital rename to these paths,
    
    if paths is merged, you have:
    a/0.ext
    a/1.ext
    b/2.ext
    b/3.ext
    b/4.ext

    else you have:
    a/0.ext
    a/1.ext
    b/0.ext
    b/1.ext
    b/2.ext
    ''', 
    '-i':
    '''
    ignore pattern, regex.
    ignore the paths that match the pattern
    ''',
    '-k':
    '''
    can be 0 or 1.
    0: not keep extension, will apply modifies also to extension
    1: keep extension, not apply mosifies to extension
    ''',
    '-o':
    '''
    can be 0 or 1.
    0: run silently
    1: output logs
    ''',
    '-d':
    '''
    can be 0 or 1.
    0: apply the modifactions to real file system
    1: dry-run, print result only, not do any real modifaction
    '''
}
    
option_defaults = {
    '-p':'',
    '-r':'2',
    '-m':'0', 
    '-i':r'(?!)',
    '-d':'1',
    '-k':'1',
    '-o':'1',
    '-s': '0',
    '-dsn': '0', 
    '-di': r'[\s\S]*', 
    '-dim': '0', 
    '-dic': '-1', 
}

mode_list = {'help', 'title'}

mode_description = {
    'help': 'show helps',
    'title': 'title the file name',
    
}

##############################################

def get_option_list():
    return option_list

def get_option_desc(opt:str)->str:
    if opt in option_descriptions:
        return option_descriptions[opt]
    else:
        return ''

def get_option_namespace(opt:str)->str:
    if opt in option_namespace:
        return option_namespace[opt]
    else:
        return ''
    
def get_option_default(opt:str)->str:
    if opt in option_defaults:
        return option_defaults[opt]
    else:
        return ''

def get_mode_list():
    return mode_list

def get_mode_desc(mode:str)->str:
    if mode in mode_list:
        return mode_description[mode]
    else:
        return ''

############################################

def parse_args()->{str:[str]}:
    import sys
    if len(sys.argv) < 2:
        return {}

    result = {'mode':[]}
    current_opt = 'mode'
    for token in sys.argv[1:]:
        if token.startswith('-'):
            result[token] = result[token] if token in result else []
            current_opt = token
        else:
            result[current_opt].append(token)

    return result

def get_option(args, opt:str):
    return args[opt] if opt in args else []
    
# def get_option_with_default(args, opt:str):
#     result = get_option(args, opt)
#     result = result if result else [get_option_default(opt)]
#     return result

def parse_path(args):
    '''parse paths from the given args, respect -p -r -m -i and -s options'''
    '''non-exist path and repetive path will be ignore and filter out'''
    import os.path as p
    import os
    
    result = {} # k:v = dirname:[path]

    # === append and filter results, -p and -r handled here ===
    recursive = get_option(args, '-r')
    recursive = recursive[-1] if recursive else get_option_default('-r')

    def append_result(path:str):
        if p.exists(path):
            dirname = p.dirname(path)
            result[dirname] = result[dirname] if dirname in result else []
            result[dirname].append(path)

    if recursive == '0':
        for path in get_option(args, '-p'):
            append_result(path)

    if recursive == '1':
        for path in get_option(args, '-p'):
            if not p.isdir(path): # is a file
                append_result(path)
            else:
                for sub in os.listdir(path):
                    append_result(p.join(p.dirname(path), sub))

    if recursive == '2':
        for path in get_option(args, '-p'):
            if not p.isdir(path): # is a file
                append_result(path)
            else:
                for dirpath, dirnames, filenames in os.walk(path):
                    for filename in filenames:
                        append_result(p.join(dirpath, filename))

    # === handle ignore pattern, -i handled here ===
    import re
    ignore_pattern = get_option(args, '-i')
    ignore_pattern = ignore_pattern[-1] if ignore_pattern else get_option_default('-i')
    
    for key in result.keys():
        result[key] = [path for path in result[key] if not re.search(ignore_pattern, path)]
            
    # === handle merge, -m handled here ===
    merge = get_option(args, '-m')
    merge = merge[-1] if merge else get_option_default('-m')

    merged = merge == '1'
    
    merged_result = []
    if merged:
        for paths in result.values():
            for path in paths:
                merged_result.append(path)
        merged_result = [merged_result]
    else:
        for paths in result.values():
            if paths:
                merged_result.append(paths)
                            
    result = merged_result

    # === filter out same file ===
    # deduplicated_result = []
    # all_paths = [path for path_list in result for path in path_list]
    # paths_need_remove = []
    # for i in range(len(all_paths)): # fill need remove path list 
    #     first_found = True
    #     for path in all_paths[i:]:
    #         same_file = p.samefile(all_paths[i], path)
    #         if same_file and first_found:
    #             first_found = False
    #         else:
    #             paths_need_remove.append(path)

    # for paths in result:
    #     deduplicated_result.append([path for path in paths if path not in paths_need_remove])

    # result = deduplicated_result

    # return (merged, paths)

    # sort, handle -s here 
    sort_method = get_option(args, '-s');
    sort_method = sort_method[-1] if sort_method else '0'
    reverse_sort = sort_method == '0'
    for l in result:
        l.sort(reverse=reverse_sort)

        
    return result

def should_dry_run(args):
    opt = get_option(args, '-d')
    opt = opt[-1] if opt else get_option_default('-d')
    return opt != '0'

def should_keep_ext(args):
    opt = get_option(args, '-k')
    opt = opt[-1] if opt else get_option_default('-k')
    return opt != '0'

def should_output(args):
    opt = get_option(args, '-o')
    opt = opt[-1] if opt else get_option_default('-o')
    return opt != '0'

def should_show_recurse_warning(args):
    import os
    import os.path as p

    has_dir_in_path = False
    has_recurse_option = False
    
    paths = get_option(args, '-p')
    for path in paths:
        if p.isdir(path) and os.exists(path):
            has_dir_in_path = True
            break

    recursive = get_option(args, '-r')
    recursive = recursive[-1] if recursive else get_option_default('-r')
    has_recurse_option = recursive != 0

    return has_dir_in_path and has_recurse_option

def promopt_user_accept_recurse_warning(args):
    if (should_show_recurse_warning(args)):
        user = input('!!! You will process directory recursively, enter YES to continue, or any other to exit')
        if user == 'YES':
            return True
        else:
            return False
    else:
        return True

##################################################

def print_if(cond:bool, message:str):
    if cond:
        print(message)

def print_if_arg(args, message:str):
    if '-o' in args:
        value = args['-o'][0] if args['-o'] else get_option_default('-o')
        if value == '1':
            print(message)
            
def print_mode_info(mode:str, accept_opt:[str], args):
    print('=== MODE {0} ==='.format(mode.upper()))

    accepted_args = {}
    ignored_args = {}

    for opt, val in args.items():
        if opt == 'mode': # skip mode
            continue
        if opt in accept_opt:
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

def print_mode_end(mode:str):
    print('=== END MODE {0} ==='.format(mode.upper()))
    
def print_dry_run_info(args):
    if should_dry_run(args):
        print('///// DRY RUN /////')

############################################    
    
def m_help(args, path_lists:[[str]]):
    print_mode_info('help', [], args)
    
    print('useage: rere <mode> [options]')
    print('if mode not accept an option, that option will be ignored')
    print()
    print('Modes:\n')
    for mode in get_mode_list():
        print(mode + ': ' + get_mode_desc(mode))
    print()
    print('Options:\n')
    for opt in get_option_list():
        print(opt + ': ' + get_option_namespace(opt) + ', default is ' + '"' + get_option_default(opt) + '"\n' + get_option_desc(opt))

    print_mode_end('help')
        
def m_title(args, path_lists:[[str]]):
    print_mode_info('title', ['-k', '-o'], args)
    
    import os.path as p

    keep_ext = should_keep_ext(args)
    print_to_screen = should_output(args)
    
    for i in range(len(path_lists)):
        for j in range(len(path_lists[i])):
            path = path_lists[i][j]
            
            dirname = p.dirname(path)
            basename = p.basename(path)
            
            if (keep_ext):
                (name, ext) = p.splitext(basename)
                new_name = name.title() + ext
            else:
                new_name = basename.title()

            dest = p.join(dirname, new_name)

            path_lists[i][j] = dest
            
            if print_to_screen:
                print(path, '->', dest)

    print_mode_end('title')
      
def m_digital(args, path_lists:[[str]]):
    print_mode_info('digital', ['-k', '-o', '-dsn', 'di', 'dim', 'dic'], args)

    
    
    print_mode_end('digital')
    
##########################################

def rere():
    import copy
    import os
    import traceback
    
    parsed_args = parse_args()

    print_dry_run_info(parsed_args)
    
    if not promopt_user_accept_recurse_warning(parsed_args):
        print('user exit.')
    elif 'mode' not in parsed_args or not parsed_args['mode']:
        print('no mode specified, exit.\nuse *rere help* to see mode and options.')
    else:
        src_path_lists = parse_path(parsed_args)
        dest_path_lists = copy.deepcopy(src_path_lists)
        for mode in parsed_args['mode']:
            if mode == 'help':
                m_help(parsed_args, dest_path_lists)
            elif mode == 'title':
                m_title(parsed_args, dest_path_lists)
            else:
                print('unknown mode: {0}, skipped.\nuse *rere help* to see mode and options.'.format(mode))

        if should_dry_run(parsed_args):
            print('done.')
        else:
            print('not dry run, apply changes to real file system.')
            print('applying...')
            try: 
                for src_paths, dest_paths in zip(src_path_lists, dest_path_lists):
                    for src_path, dest_path in zip(src_paths, dest_paths):
                        os.rename(src_path, dest_path)
            except:
                print('error while applying rename.\n')
                traceback.print_exc()
                return 
            else:
                print('apply completed.')
                
rere()

    

    
