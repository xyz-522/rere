from option import *
from mode import *


class m_check(mode):
    def __init__(self):
        super().__init__(':check', 'check whether paths can be renamed', option_container([
            option('-o', 'err',
                   '''
                   choose the paths to print:

                   "all" or "a": print every path and mark it as normal or error
                   "error" or "err": print only paths that may fail
                   "counterror", "errorcount", "counterr", "errcount", "cerr", or "errc": print the number of paths that may fail
                   "bool" or "b": print whether any path may fail
                   '''),
        ]))

    def run_mode_internal(self, src_paths:[[str]], processed_paths:[[str]], args:{str:[str]}):
        import os
        import os.path as p

        values = args.get('-o', [])
        output = str(values[-1] if values else self.options.get_default('-o')).lower()

        if output in ('all', 'a'):
            output_mode = 'all'
        elif output in ('error', 'err'):
            output_mode = 'error'
        elif output in ('counterror', 'errorcount', 'counterr', 'errcount', 'cerr', 'errc'):
            output_mode = 'count'
        elif output in ('bool', 'b'):
            output_mode = 'bool'
        else:
            raise ValueError('invalid -o value for :check: {0}'.format(output))

        windows = os.name == 'nt'
        # Track the original sources and current planned occupants to detect conflicts
        # across the full sequence of renames.
        source_paths = {
            p.normcase(p.abspath(path))
            for group in src_paths
            for path in group
        }
        occupied_paths = set(source_paths)
        planned_destinations = set()
        results = []
        error_count = 0

        for group_index, path_group in enumerate(processed_paths):
            source_group = src_paths[group_index] if group_index < len(src_paths) else []
            result_group = []

            for path_index, dest in enumerate(path_group):
                src = source_group[path_index] if path_index < len(source_group) else ''
                errors = []

                # A rename needs an existing source; null characters cannot be passed
                # to filesystem path operations.
                if not src:
                    errors.append('source does not exist')
                elif '\0' in src:
                    errors.append('source path contains a null character')
                elif not os.path.lexists(src):
                    errors.append('source does not exist')

                # The destination must name a file. On Windows, reject filename
                # characters, trailing dot/space, and reserved device names.
                basename = p.basename(dest)
                if not basename:
                    errors.append('destination has no filename')
                if '\0' in dest:
                    errors.append('destination path contains a null character')
                elif windows and basename:
                    invalid_chars = '<>:"|?*'
                    if any(ord(char) < 32 or char in invalid_chars for char in basename):
                        errors.append('destination filename contains an invalid character')
                    if basename.endswith(('.', ' ')):
                        errors.append('destination filename ends with a dot or space')
                    reserved_name = basename.split('.', 1)[0].upper()
                    if (reserved_name in ('CON', 'PRN', 'AUX', 'NUL')
                            or reserved_name in ('COM' + str(i) for i in range(1, 10))
                            or reserved_name in ('LPT' + str(i) for i in range(1, 10))):
                        errors.append('destination filename is reserved on Windows')

                # The destination's parent must exist and allow creating/renaming files.
                dest_dir = p.dirname(dest) or os.curdir
                if '\0' not in dest:
                    if not p.isdir(dest_dir):
                        errors.append('destination directory does not exist')
                    elif not os.access(dest_dir, os.W_OK):
                        errors.append('destination directory is not writable')

                # Renaming also requires write permission on the source's parent.
                src_dir = p.dirname(src) or os.curdir
                if (src and '\0' not in src and os.path.lexists(src)
                        and not os.access(src_dir, os.W_OK)):
                    errors.append('source directory is not writable')

                # Earlier planned renames can move a source away before this step.
                normalized_dest = p.normcase(p.abspath(dest))
                normalized_src = p.normcase(p.abspath(src)) if src else ''
                if normalized_src and normalized_src not in occupied_paths:
                    errors.append('source has already been moved by an earlier path')

                # Detect existing files not participating in the rename and duplicate
                # destinations, while allowing a destination vacated by an earlier move.
                if normalized_dest != normalized_src:
                    dest_exists = '\0' not in dest and os.path.lexists(dest)
                    dest_is_occupied = (
                        normalized_dest in planned_destinations
                        or (dest_exists and normalized_dest not in source_paths)
                        or (dest_exists and normalized_dest in occupied_paths)
                    )
                    if dest_is_occupied:
                        errors.append('destination already exists')

                # Update the simulated filesystem only for paths that passed checks.
                if errors:
                    error_count += 1
                elif normalized_dest != normalized_src:
                    occupied_paths.discard(normalized_src)
                    occupied_paths.add(normalized_dest)
                    planned_destinations.add(normalized_dest)

                # Print either every result or only paths with at least one problem.
                if output_mode in ('all', 'error') and (output_mode == 'all' or errors):
                    status = 'ERROR: ' + '; '.join(errors) if errors else 'OK'
                    print('{0} -> {1}: {2}'.format(src, dest, status))

                result_group.append(dest)

            results.append(result_group)

        # Summary-only output modes report the number or presence of possible errors.
        if output_mode == 'count':
            print(error_count)
        elif output_mode == 'bool':
            print('True' if error_count else 'False')

        return results
