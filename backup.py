# -*- coding: utf-8 -*-

import argparse
import os
import subprocess
import datetime
import yaml
import shutil

BACKUP_PRG = 'robocopy.exe'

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

        self._source_dir = args.source_dir
        self._target_dir = args.target_dir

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


    def _copy_dir(self, item, exclude):
        """
        copy item to target
        """
        cmd = [
            self._BACKUP_PRG
        ]

        source = os.path.join(self._source_dir, item)
        target = os.path.join(self._target_dir, item)
        items = self._FILES
        param = self._PARAMETERS

        if os.path.isfile(source):
            source = self._source_dir
            target = self._target_dir
            items = item
            param = self._FILE_PARAMETERS

        to_copy = [
            source,
            target,
            items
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

        if self._verbose:
            print(' '.join(cmd))
            return

        try:
            subprocess.check_call(cmd)
        except subprocess.CalledProcessError as err:
            if err.returncode in {0,1,2,3}:
                print('Ok.')
                return
            print (f'COPYERROR: {err.returncode}')
            print (f'   Check logfile {self._log_filename}')

        print ('Ok.')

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

        if not self._backup_dirs:
            self._backup_dirs = self._read_yaml()

        for directory, exclude in self._backup_dirs.items():
            print (f'Now processing {directory}')
            self._copy_dir(directory, exclude)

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
    args = process_arguments()

    if args.backup_list and not os.path.isfile(args.backup_list):
        print(f'Cannot find: {args.backup_list}')
        return 1

    if shutil.which(BACKUP_PRG) is None:
        print(f'Cannot find backup program {BACKUP_PRG}')
        return 1

    bckup = Backup(BACKUP_PRG, args)
    bckup.backup()

if __name__ == '__main__':
    exit(main())
