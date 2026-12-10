@echo off
set IP_BALANCA=192.168.0.45
set PORTA_BALANCA=8080
set PASTA_SALVAMENTO=C:\Users\User\Desktop\balanca01
set NOME_ARQUIVO=peso.txt

set EXECUTAVEL=C:\Users\User\Desktop\balanca01\balanca01.exe

"%EXECUTAVEL%" %IP_BALANCA% %PORTA_BALANCA% "%PASTA_SALVAMENTO%" "%NOME_ARQUIVO%"


