import weakref

from option import *
from mode import *

from mode_help import m_help

# fill global options 
global_options = option_container({
    option('-p', '',
              '''
              the path to modify.
              any non-exist path will be ignored. 
              can be specified multiple times, like
              -p path/to/file.jpg -p path/to/dir
              or
              -p path/to/file.jpg path/to/dir
              '''),
    option('-r', '2',
              '''
              can be 0, 1, or 2.
              0: if path is a dir, only rename the dir itself, won't recurse into subpaths
              1: if path is a dir, will recurse into child paths of this dir, but not into grandchild paths
              2: if path is a dir, will recurse into all child paths of this dir
              '''),
    option('-m', '0',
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
              '''),
    option('-i', r'(?!)',
              '''
              ignore pattern, regex.
              ignore the paths that match the pattern
              '''),
    option('-s', '0',
              '''
              sort method, can be 0 or 1.
              0: sort ascending
              1: sort descending
              '''),
    option('-d', '1',
              '''
              can be 0 or 1.
              0: apply the modifactions to real file system
              1: dry-run, print result only, not do any real modifaction

              note dry-run just skip the applying, so it still can be different result when run on real file system.
              such as some error may occured during renaming, but the dry-run skip the step to modify real file, so may not trigger this error.
              '''),
})

# build modes list

m_help_inst = m_help(global_options, mode_container([]))

modes = mode_container([
    m_help_inst, 
])

m_help_inst.modes = weakref.proxy(modes)


option_list = [
    '-p', '-r', '-m', '-i', '-s', '-d', # global options 
    '-k', '-o', # GENERAL mode options
    '-dsn', '-dinc', '-dinc-ps', '-dinc-ms', '-dins', '-dins-p', '-dins-c' # digital mode options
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
    '-dinc': 'DIGITAL MODE',
    '-dinc-ms': 'DIGITAL MODE',
    '-dinc-ps': 'DIGITAL MODE',
    '-dins': 'DIGITAL MODE',
    '-dins-p': 'DIGITAL MODE',
    '-dins-c': 'DIGITAL MODE',
}

option_descriptions = {
    '-dinc-ps':
    '''
    increase step per path, used by -dinc modes 2 and 3.
    ''',
    '-dinc-ms':
    '''
    increase step per match, used by -dinc modes 1, 3 and 4.
    ''',
    '-dinc':
    '''
    can be 0, 1, 2, 3 or 4.
    how the digital is increased.

    0: use -dsn as both path and match digital.
    1: use -dsn as path digital, then increase per match based on path digital.
    2: increase the digital per path, and use the path digital as match digital.
    3: increase the digital per path, then increase per match based on path digital.
    4: ignore path digital, increase the digital per match over all paths.
    ''',
    '-dins-c':
    '''
    the max match count to insert or replace.
    negative number or invalid value means all of the matches.
    ''', 
    '-dins-p':
    '''
    insert position, can be 0, 1 or 2.
    0: replace the match specified by -dins.
    1: insert BEFORE the match specified by -dins.
    2: insert AFTER the match specified by -dins.
    ''', 
    '-dins':
    '''
    a regular expression matching the text to replace or insert around.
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

    note dry-run just skip the applying, so it still can be different result when run on real file system.
    such as some error may occured during renaming, but the dry-run skip the step to modify real file, so may not trigger this error.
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
    '-dinc': '2',
    '-dinc-ps': '1',
    '-dinc-ms': '1',
    '-dins': r'[\s\S]*',
    '-dins-p': '0',
    '-dins-c': '-1',
}

mode_list = {'help', 'title', 'digital'}

mode_description = {
    'help': 'show helps',
    'title': 'title the file name',
    'digital': 'add or replace digital sequence in file names',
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

def parse_args()->({str:[str]}, [(str, {str:[str]})]):
    '''return a tuple, '''
    '''the first element is the global options, and the second is a list of (mode, options) tuple.'''
    
    import sys
    if len(sys.argv) < 2:
        return (dict(), list())

    global_args = {'':[]}
    list_of_mode_with_args = []
    
    current_args = global_args
    current_opt = ''

    for token in sys.argv[1:]:
        if token.startswith('-'):
            current_args[token] = current_args[token] if token in current_args else []
            current_opt = token
        elif token.startswith(':'):
            new_args = {'':[]}
            list_of_mode_with_args.append((token, new_args))
            current_args = new_args
            current_opt = ''
        else:
            current_args[current_opt].append(token)

    return (global_args, list_of_mode_with_args)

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

    print_line_break = False
    def append_result(path:str):
        if p.exists(path):
            dirname = p.dirname(path)
            result[dirname] = result[dirname] if dirname in result else []
            result[dirname].append(path)
        else:
            nonlocal print_line_break
            print_line_break = True
            print('!!! path not exist, ignored: ' + path)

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
                        
    if print_line_break:
        print()
                        
    # === handle ignore pattern, -i handled here ===
    import re
    ignore_pattern = get_option(args, '-i')
    ignore_pattern = ignore_pattern[-1] if ignore_pattern else get_option_default('-i')

    new_result = dict()
    for key in result.keys():
        new_result[key] = [path for path in result[key] if not re.search(ignore_pattern, path)]

    print_line_break = False
    for key in result.keys():
        for p in result[key]:
            if p not in new_result[key]:
                print_line_break = True
                print('path ignored by pattern: ' + path)

    if print_line_break:
        print()

    result = new_result
            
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
        user = input('!!! You will process directory recursively, enter YES to continue, or any other to exit:')
        if user == 'YES':
            return True
        else:
            return False
    else:
        return True

def all_path_count(paths:[[str]]):
    count = 0
    for path_list in paths:
        count = count + len(path_list)

    return count
    
def promopt_user_accept_apply(src_paths:[[str]], dest_paths:[[str]]):
    count = 0
    for path_list in dest_paths:
        count = count + len(path_list)

    if count <= 0:
        return True
        
    user = input('will apply {0} renames, enter YES to continue, or any other to exit:'.format(count))
    return user == 'YES'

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
    
def print_dry_run_start(args):
    dry_run = should_dry_run(args)
    if dry_run:
        print('///// DRY RUN /////\n')
    return dry_run

def print_dry_run_end(args):
    dry_run = should_dry_run(args)
    if dry_run:
        print('///// END DRY RUN /////\n')
    return dry_run

def print_start(args):
    print_dry_run_start(args)

def print_end(args):
    print('done.\n')
    print_dry_run_end(args)
        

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
    print_mode_info(
        'digital',
        ['-k', '-o', '-dsn', '-dinc', '-dinc-ps', '-dinc-ms', '-dins', '-dins-p', '-dins-c'],
        args,
    )

    import os.path as p
    import re

    def option_value(option, default):
        values = get_option(args, option)
        return values[-1] if values else get_option_default(option) or default

    def int_option(option, default):
        try:
            return int(option_value(option, str(default)))
        except (TypeError, ValueError):
            return default

    start_digital = int_option('-dsn', 0)
    increment_mode = int_option('-dinc', 2)
    if increment_mode not in (0, 1, 2, 3, 4):
        increment_mode = 2
    path_step = int_option('-dinc-ps', 1)
    match_step = int_option('-dinc-ms', 1)
    insert_position = int_option('-dins-p', 0)
    if insert_position not in (0, 1, 2):
        insert_position = 0
    match_limit = int_option('-dins-c', -1)
    keep_ext = should_keep_ext(args)
    print_to_screen = should_output(args)

    try:
        pattern = re.compile(option_value('-dins', r'[\s\S]*'))
    except re.error as error:
        print('invalid -dins regular expression: {0}'.format(error))
        print_mode_end('digital')
        return

    global_match_digital = start_digital
    for paths in path_lists:
        path_digital = start_digital
        for index, path in enumerate(paths):
            dirname = p.dirname(path)
            basename = p.basename(path)
            if keep_ext:
                name, ext = p.splitext(basename)
            else:
                name, ext = basename, ''

            if increment_mode in (0, 1):
                match_digital = start_digital
            elif increment_mode in (2, 3):
                match_digital = path_digital
            else:
                match_digital = global_match_digital

            match_count = 0

            def replace_match(match):
                nonlocal match_count, match_digital, global_match_digital
                if match_limit >= 0 and match_count >= match_limit:
                    return match.group(0)

                digital = str(match_digital)
                matched_text = match.group(0)
                if insert_position == 0:
                    replacement = digital
                elif insert_position == 1:
                    replacement = digital + matched_text
                else:
                    replacement = matched_text + digital

                match_count += 1
                if increment_mode in (1, 3):
                    match_digital += match_step
                elif increment_mode == 4:
                    global_match_digital += match_step
                return replacement

            new_name = pattern.sub(replace_match, name)
            dest = p.join(dirname, new_name + ext)
            paths[index] = dest

            if print_to_screen:
                print(path, '->', dest)

            if increment_mode in (2, 3):
                path_digital += path_step

    print_mode_end('digital')
    
##########################################

def rere():
    import copy
    import os
    import traceback
    
    parsed_args = parse_args()

    print_start(parsed_args[0])

    if len(parsed_args[1]) <= 0:
        print('no mode specified, run *rere :help* to see helps.')
    elif not promopt_user_accept_recurse_warning(parsed_args[0]):
        print('user exit.')
    else:
        src_path_lists = parse_path(parsed_args[0])
        dest_path_lists = copy.deepcopy(src_path_lists)
        print(parsed_args)
        for mode, args in parsed_args[1]:
            mode_inst = modes.get(mode)
            if mode_inst:
                dest_path_lists = mode_inst.run_mode(dest_path_lists, args)
            else:
                print('unknown mode: {0}, skipped.\nuse *rere help* to see mode and options.'.format(mode))

        if all_path_count(dest_path_lists) <= 0:
            print('path list is empty, no changes will be applied.')
        elif not promopt_user_accept_apply(src_path_lists, dest_path_lists):
            print('user exit.')
        elif should_dry_run(parsed_args):
            print('dry run...')
        else:
            print('not dry run, apply changes to real file system.')
            print('applying...')
            try: 
                for src_paths, dest_paths in zip(src_path_lists, dest_path_lists):
                    for src_path, dest_path in zip(src_paths, dest_paths):
                        os.rename(src_path, dest_path)
            except:
                print('error while applying rename:\n')
                traceback.print_exc()
                return 
            else:
                print('apply completed.')
            
    print_end(parsed_args[1])
                
rere()

    

    
