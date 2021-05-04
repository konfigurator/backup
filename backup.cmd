@echo off
echo Bitte Diskettenlaufwerk einstecken
Pause
if not exist y:\bin_da.txt goto ellol
call c:\apps\python39\python c:\apps\backup.py --source-dir c:\users\mutti --target-dir y:\mutti --log-dir c:\logs --backup-list c:\apps\backup_list.txt --mirror
echo Fertig
goto end
:ellol
echo Kann das Laufwerk nicht finden - Den Meister verständigen
goto end
:end
Pause