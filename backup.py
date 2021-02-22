# -*- coding: utf-8 -*-

import argparse
import os
import subprocess
import datetime


class Backup(object):
    """
    helper class for backups
    """
    _BACKUP_PRG = 'robocopy.exe'
    _PARAMETERS = [
            '/MIR',
            '/XJ',
    ] 

    _FILE_PARAMETERS = [
     ]

    _FILES = '*.*'

    def __init__(self, args):
        """
        init class
        """

        super(Backup, self).__init__()
        self._source_path = args.source_dir
        self._target_path = args.target_dir

        self._date_now = datetime.datetime.now()
        self._log_dir = args.log_dir
        self._log_filename = os.path.join(args.log_dir, 'backup_{}.log'.format(self._date_now.strftime('%m_%d_%Y')))

        if args.backup_dir is None:
            self._backup_list = args.backup_list
            self._backup_dirs = []

        if args.backup_list is None:
            self._backup_list = None
            self._backup_dirs = [args.backup_dir]

        if args.verbose:
            self._verbose = True
        else:
            self._verbose = False


    def _copy_dir(self, item):
        """
        copy item to target
        """
        cmd = [
            self._BACKUP_PRG
        ]
        
        to_copy = [
            os.path.join(self._source_path, item),
            os.path.join(self._target_path, item),
            self._FILES
        ]

        if os.path.isfile(os.path.join(self._source_path, item)):
            to_copy = [
                self._source_path,
                self._target_path,
                item
            ]
            cmd.extend(to_copy)
            cmd.extend(self._FILE_PARAMETERS)
        else: 
            cmd.extend(to_copy)
            cmd.extend(self._PARAMETERS)

        cmd.extend(['/XF'])
        cmd.extend(['parent.lock'])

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

    def _read_file_list(self):
        """
        """
        with open(self._backup_list, 'r') as bf:
                read_data = bf.read()
        
        if read_data:
            return [line for line in read_data.splitlines()]

    def backup(self):
        """
        """
        if not os.path.isdir(self._log_dir):
            os.makedirs(self._log_dir)

        if not self._backup_dirs:
            self._backup_dirs = self._read_file_list()

        for directory in self._backup_dirs:
            print (f'Now processing {directory}')
            self._copy_dir(directory)

def process_arguments():
    """
    parse the arguments and return the parsed object
    """
    parser = argparse.ArgumentParser()

    parser.add_argument('--source-dir', dest='source_dir', required=True, default=None)
    parser.add_argument('--target-dir', dest='target_dir', required=True, default=None)
    parser.add_argument('--log-dir', dest='log_dir', required=True, default=None)
    parser.add_argument('-v', dest='verbose', required=False, action='store_true')
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--backup-list', dest='backup_list', default=None)
    group.add_argument('--backup-dir', dest='backup_dir', default=None)

    return(parser.parse_args())

def main():
    """
    entry point
    """
    args = process_arguments()
    bckup = Backup(args)
    bckup.backup()

if __name__ == '__main__':
    exit(main())
