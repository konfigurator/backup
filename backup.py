# -*- coding: utf-8 -*-

import argparse
import os
import subprocess
import datetime
import yaml
import shutil
import platform

BACKUP_PRG = { 'Linux': 'rsync', 'Darwin': 'rsync', 'Windows': 'robocopy.exe'}

class Backup(object):
    """
    helper class for backups
    """
    _BACKUP_PRG = ''
    _PARAMETERS = [
            '/XJ',
    ]

    _FILE_PARAMETERS = [
     ]

    _FILES = '*.*'

    def __init__(self, backup_prg, args):
        """
        init class
        """

        super(Backup, self).__init__()

        self._BACKUP_PRG = backup_prg

        self._src_base_dir = args.source_dir
        self._target_base_dir = args.target_dir

        self._log_dir = args.log_dir
        self._log_filename = os.path.join(args.log_dir, 'backup_{}.log'.format(datetime.datetime.now().strftime('%m_%d_%Y')))

        if args.backup_dir is None:
            self._backup_list = args.backup_list
            self._backup_dirs = {}

        if args.backup_list is None:
            self._backup_list = None
            self._backup_dirs = {args.backup_dir: ""}

        if args.mirror:
            self._PARAMETERS.extend(['/MIR'])
        else:
            self._PARAMETERS.extend(['/E'])

        if args.verbose:
            self._verbose = True
        else:
            self._verbose = False


    def _copy_item(self, item, exclude):
        """
        item can be a file or a directory
        exclude is a list of files which are not copied
        """

        # if item is a directory the complete source path is
        # src_base_dir + item (dito for target)
        # items is the file wildcard

        source = os.path.join(self._src_base_dir, item)
        target = os.path.join(self._target_base_dir, item)
        items = self._FILES
        param = self._PARAMETERS

        # if item is a file, source and target are the base dirs
        # items is a single file to be copied

        if os.path.isfile(source):
            source = self._src_base_dir
            target = self._target_base_dir
            items = item
            param = self._FILE_PARAMETERS

        to_copy = [
            source,
            target,
            items
        ]

        cmd = self._build_cmd(to_copy, param, exclude)

        if self._verbose:
            print(' '.join(cmd))
            return

        self._execute_cmd(cmd)

    def _build_cmd(self, to_copy, param, exclude):

        cmd = [
            self._BACKUP_PRG
        ]

        cmd.extend(to_copy)
        cmd.extend(param)

        if exclude:
            cmd.extend(['/XF'])
            cmd.extend(exclude)

        if os.path.isfile(self._log_filename):
            cmd.extend(['/LOG+:{}'.format(self._log_filename)])
        else:
            cmd.extend(['/LOG:{}'.format(self._log_filename)])

        return cmd

    def _execute_cmd(self, cmd):
        try:
            subprocess.check_call(cmd)
        except subprocess.CalledProcessError as err:
            if err.returncode in {0,1,2,3}:
                print('Ok.')
                return
            print (f'COPYERROR: {err.returncode}')
            print (f'   Check logfile {self._log_filename}')

    def _read_yaml(self):
        """
        """
        with open(self._backup_list, 'r') as bf:
            data = yaml.load(bf, Loader=yaml.FullLoader)

        return data

    def backup(self):
        """
        """
        if not os.path.isdir(self._log_dir):
            os.makedirs(self._log_dir)

        # if the backup-dir parameter is omitted, read the yaml file
        if not self._backup_dirs:
            self._backup_dirs = self._read_yaml()

        for item, exclude in self._backup_dirs.items():
            print (f'Now processing {item}')
            self._copy_item(item, exclude)

def process_arguments():
    """
    parse the arguments and return the parsed object
    """
    parser = argparse.ArgumentParser()

    parser.add_argument('--source-dir', dest='source_dir', required=True, default=None)
    parser.add_argument('--target-dir', dest='target_dir', required=True, default=None)
    parser.add_argument('--log-dir', dest='log_dir', required=True, default=None)
    parser.add_argument('-v', dest='verbose', required=False, action='store_true')
    parser.add_argument('--mirror', dest='mirror', required=False, action='store_true')
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--backup-list', dest='backup_list', default=None)
    group.add_argument('--backup-dir', dest='backup_dir', default=None)

    return(parser.parse_args())

def main():
    """
    entry point
    """

    pf = platform.system()
    print(f"Running on {pf}")

    args = process_arguments()

    if args.backup_list and not os.path.isfile(args.backup_list):
        print(f'Cannot find: {args.backup_list}')
        return 1

    backup_app = BACKUP_PRG.get(pf)
    if backup_app is None:
        print(f"No valid app found for {pf}")
        return 1
    
    if shutil.which(backup_app) is None:
        print(f'Cannot find backup program {backup_app}')
        return 1

    bckup = Backup(backup_app, args)
    bckup.backup()

if __name__ == '__main__':
    exit(main())
