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
    option('-r', 'all',
              '''
              "n" or "0": if path is a dir, only rename the dir itself, won't recurse into subpaths
              "once" or "1": if path is a dir, will recurse into child paths of this dir, but not into grandchild paths
              "all" or "2": if path is a dir, will recurse into all child paths of this dir
              '''),
    option('-m', 'n',
              '''
              whether to merge different paths.
              "n" or "0": do not merge different paths
              "y" or "1": merge different paths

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
    option('-s', 'asc',
              '''
              sort method.
              "asc" or "0": sort ascending
              "desc" or "1": sort descending
              '''),
    option('-d', 'y',
              '''
              "n" or "0": apply the modifications to the real file system
              "y" or "1": print the result only, do not make any real modifications

              note dry-run just skip the applying, so it still can be different result when run on real file system.
              such as some error may occured during renaming, but the dry-run skip the step to modify real file, so may not trigger this error.
              '''),
})

# build modes list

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
    '''if option not exist in args, return a empty list'''
    return args[opt] if opt in args else []

def parse_path(args):
    '''parse paths from the given args, respect -p -r -m -i and -s options'''
    '''non-exist path and repetive path will be ignore and filter out'''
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
            print('!!! path not exist, ignored: ' + path)

    if recursive in ('n', '0'):
        for path in get_option(args, '-p'):
            append_result(path)

    elif recursive in ('once', '1'):
        for path in get_option(args, '-p'):
            if not p.isdir(path): # is a file
                append_result(path)
            else:
                for sub in os.listdir(path):
                    append_result(p.join(p.dirname(path), sub))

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
                print('path ignored by pattern: ' + path)

    if print_line_break:
        print()

    result = new_result
            
    # === handle merge, -m handled here ===
    merge = get_option(args, '-m')
    merge = merge[-1] if merge else global_options.get_default('-m')
    merge = merge.lower()

    merged = merge in ('y', '1')
    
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
    return opt not in ('n', '0')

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
    recursive = recursive[-1] if recursive else global_options.get_default('-r')
    recursive = recursive.lower()
    has_recurse_option = recursive in ('once', '1', 'all', '2')

    return has_dir_in_path and has_recurse_option

def promopt_user_accept_recurse_warning(args):
    if (should_show_recurse_warning(args)):
        user = input('!!! you will process directory recursively, enter YES to continue, or any other to exit:')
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
        print('no mode specified, run *rere :help* to see helps.')
    elif not promopt_user_accept_recurse_warning(parsed_args[0]):
        print('user exit.')
    else:
        src_path_lists = parse_path(parsed_args[0])
        dest_path_lists = copy.deepcopy(src_path_lists)
        
        for mode, args in parsed_args[1]:
            mode_inst = modes.get(mode)
            if mode_inst:
                dest_path_lists = mode_inst.run_mode(src_path_lists, dest_path_lists, args)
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

    

    
