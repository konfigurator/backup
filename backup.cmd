@echo off
echo Bitte Diskettenlaufwerk einstecken
Pause
if not exist y:\bin_da.txt goto ellol
robocopy c:\users\mutti\documents y:\mutti\documents *.* /E /R:0 /XJ /log:y:\rcopy_mutti.log
rem robocopy c:\xampp y:\xampp *.* /E /R:0 /XJ /log:y:\rcopy_xampp.log
rem robocopy c:\www y:\www *.* /E /R:0 /XJ /log:y:\rcopy_www.log

echo Fertig
goto end
:ellol
echo Kann das Laufwerk nicht finden - Den Meister verständigen
goto end
:end
Pause