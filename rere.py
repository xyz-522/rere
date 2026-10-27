import weakref

from option import *
from mode import *

from mode_help import m_help
from mode_title import m_title
from mode_digital import m_digital
from mode_prefix import m_prefix
from mode_suffix import m_suffix
from mode_repairext import m_repairext
from mode_md5 import m_md5
from mode_replace import m_replace
from mode_align import m_align
from mode_tag import m_tag
from mode_untag import m_untag
from mode_check import m_check

# define global options
global_options = option_container({
    option('-p', '',
              '''
              paths to modify.
              paths that do not exist will be ignored.
              this option can be specified multiple times, for example:
              -p path/to/file.jpg -p path/to/dir
              or:
              -p path/to/file.jpg path/to/dir
              '''),
    option('-r', 'all',
              '''
              "n", "f", or "0": rename a directory only; do not process its contents
              "once" or "1": process immediate children of a directory, but not deeper descendants
              "all" or "2": recursively process all descendants of a directory
              '''),
    option('-m', 'n',
              '''
              whether to merge paths from different directories.
              "n", "f", or "0": keep paths grouped by directory
              "y", "t", or "1": merge paths into a single group

              for example, given these paths:
              a/file1.ext 
              a/file2.ext
              b/file3.ext
              b/file4.ext
              b/file5.ext
              applying :digital with merging enabled produces:
  
              a/0.ext
              a/1.ext
              b/2.ext
              b/3.ext
              b/4.ext
  
              with merging disabled, it produces:
              a/0.ext
              a/1.ext
              b/0.ext
              b/1.ext
              b/2.ext
              '''),
    option('-i', r'(?!)',
              '''
              regular expression for paths to ignore.
              matching paths will be skipped.
              '''),
    option('-s', 'asc',
              '''
              sort order.
              "asc" or "0": sort ascending
              "desc" or "1": sort descending
              '''),
    option('-d', 'y',
              '''
              "n", "f", or "0": apply changes to the file system
              "y", "t", or "1": show the results without changing any files

              note: a dry run skips filesystem changes, so its results may differ from an actual run.
              for example, an error that occurs during renaming may not be detected during a dry run.
              '''),
})

# define available modes

m_help_inst = m_help(global_options, mode_container([]))

modes = mode_container([
    m_help_inst,
    m_title(), 
    m_digital(), 
    m_prefix(),
    m_suffix(),
    m_repairext(),
    m_md5(),
    m_replace(),
    m_align(),
    m_tag(),
    m_untag(),
    m_check(),
])

m_help_inst.modes = weakref.proxy(modes)

###############################################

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
            option = token.lower()
            current_args[option] = current_args[option] if option in current_args else []
            current_opt = option
        elif token.startswith(':'):
            new_args = {'':[]}
            list_of_mode_with_args.append((token.lower(), new_args))
            current_args = new_args
            current_opt = ''
        else:
            current_args[current_opt].append(token)

    return (global_args, list_of_mode_with_args)

def get_option(args, opt:str):
    '''if option not exist in args, return a empty list'''
    return args.get(opt.lower(), [])

def parse_path(args):
    '''parse paths from the given arguments using -p, -r, -m, -i, and -s'''
    '''ignore paths that do not exist or appear more than once'''
    import os.path as p
    import os
    
    result = {} # k:v = dirname:[path]

    # === append and filter results, -p and -r handled here ===
    recursive = get_option(args, '-r')
    recursive = recursive[-1] if recursive else global_options.get_default('-r')
    recursive = recursive.lower()

    print_line_break = False
    def append_result(path:str):
        if p.exists(path):
            dirname = p.dirname(path)
            result[dirname] = result[dirname] if dirname in result else []
            result[dirname].append(path)
        else:
            nonlocal print_line_break
            print_line_break = True
            print('!!! path does not exist; ignoring: ' + path)

    if recursive in ('n', 'f', '0'):
        for path in get_option(args, '-p'):
            append_result(path)

    elif recursive in ('once', '1'):
        for path in get_option(args, '-p'):
            if not p.isdir(path): # is a file
                append_result(path)
            else:
                for sub in os.listdir(path):
                    append_result(p.join(path, sub))

    # elif recursive in ('all', '2'):
    else: 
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
    ignore_pattern = ignore_pattern[-1] if ignore_pattern else global_options.get_default('-i')

    new_result = dict()
    for key in result.keys():
        new_result[key] = [path for path in result[key] if not re.search(ignore_pattern, path)]

    print_line_break = False
    for key in result.keys():
        for p in result[key]:
            if p not in new_result[key]:
                print_line_break = True
                print('ignoring path that matches the pattern: ' + path)

    if print_line_break:
        print()

    result = new_result
            
    # === handle merge, -m handled here ===
    merge = get_option(args, '-m')
    merge = merge[-1] if merge else global_options.get_default('-m')
    merge = merge.lower()

    merged = merge in ('y', 't', '1')
    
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
    sort_method = sort_method.lower()
    reverse_sort = sort_method in ('desc', '1')
    for l in result:
        l.sort(reverse=reverse_sort)

        
    return result

def should_dry_run(args):
    opt = get_option(args, '-d')
    opt = opt[-1] if opt else global_options.get_default('-d')
    opt = opt.lower()
    return opt not in ('n', 'f', '0')

def should_show_recurse_warning(args):
    import os
    import os.path as p

    has_dir_in_path = False
    has_recurse_option = False
    
    paths = get_option(args, '-p')
    for path in paths:
        if p.isdir(path) and p.exists(path):
            has_dir_in_path = True
            break

    recursive = get_option(args, '-r')
    recursive = recursive[-1] if recursive else global_options.get_default('-r')
    recursive = recursive.lower()
    has_recurse_option = recursive in ('once', '1', 'all', '2')

    return has_dir_in_path and has_recurse_option

def promopt_user_accept_recurse_warning(args):
    if (should_show_recurse_warning(args)):
        user = input('!!! directories will be processed recursively. enter YES to continue, or anything else to exit: ')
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
        
    rename_word = 'rename' if count == 1 else 'renames'
    user = input('this will apply {0} {1}. enter YES to continue, or anything else to exit: '.format(count, rename_word))
    return user == 'YES'

##################################################
    
def print_dry_run_start(args):
    dry_run = should_dry_run(args)
    print()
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
    
##########################################

def rere():
    import copy
    import os
    import traceback
    
    parsed_args = parse_args()

    print_start(parsed_args[0])

    if len(parsed_args[1]) <= 0:
        print('no mode specified. run "rere :help" to see the available modes and options.')
    elif not promopt_user_accept_recurse_warning(parsed_args[0]):
        print('exiting at the user\'s request.')
    else:
        src_path_lists = parse_path(parsed_args[0])
        dest_path_lists = copy.deepcopy(src_path_lists)
        
        for mode, args in parsed_args[1]:
            mode_inst = modes.get(mode)
            if mode_inst:
                dest_path_lists = mode_inst.run_mode(src_path_lists, dest_path_lists, args)
            else:
                print('unknown mode: {0}; skipping it.\nrun "rere :help" to see the available modes and options.'.format(mode))

        if all_path_count(dest_path_lists) <= 0:
            print('the path list is empty; no changes will be applied.')
        elif not promopt_user_accept_apply(src_path_lists, dest_path_lists):
            print('exiting at the user\'s request.')
        elif should_dry_run(parsed_args[0]):
            print('dry run; no changes were applied.')
        else:
            print('applying changes to the file system...')
            try: 
                for src_paths, dest_paths in zip(src_path_lists, dest_path_lists):
                    for src_path, dest_path in zip(src_paths, dest_paths):
                        os.rename(src_path, dest_path)
            except:
                print('an error occurred while applying the renames:\n')
                traceback.print_exc()
                return 
            else:
                print('all changes were applied successfully.')
            
    print_end(parsed_args[0])
                
rere()

    

    
