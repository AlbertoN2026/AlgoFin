[app]

# 1. Configurações Básicas
title = AlgoFin
# package.name e package.domain foram mantidos para que a v1.3 atualize a versão
# já instalada nos aparelhos (mudá-los cria outro aplicativo e o progresso salvo
# não acompanha). Para uma publicação nova, prefira algo como br.unicamp.algofin.
package.name = algofinteste
package.domain = br.com.aldair
source.dir = .
source.include_exts = py,png,jpg,kv,json
# Arquivos que não vão para o aparelho
source.exclude_dirs = __pycache__, bin, .buildozer
# O logotipo antigo não entra no APK, mesmo que o arquivo continue no repositório
source.exclude_patterns = logo.png
version = 1.3

# Ícone do aplicativo (512 x 512) e tela de abertura, sem logotipo
icon.filename = %(source.dir)s/icone.png
presplash.filename = %(source.dir)s/presplash.png
android.presplash_color = #F5F7F6

# 2. Requisitos: Limpos e Sem Travas de Versão do Python
requirements = python3,kivy==2.3.0,kivymd==1.1.1,requests,urllib3,certifi,idna,charset-normalizer

# 3. Configurações do Android
orientation = portrait
fullscreen = 0
android.permissions = INTERNET
android.api = 33
android.minapi = 24
android.ndk = 25b
android.archs = arm64-v8a, armeabi-v7a
android.accept_sdk_license = True
# Versão fixa das build-tools: sem ela, o Buildozer tenta instalar a mais nova
# listada pelo Google (às vezes uma versão de teste, como 38.0.0rc1, que não
# pode ser instalada), e a compilação para com "Aidl not found".
android.build_tools_version = 34.0.0

# 4. A MÁQUINA DO TEMPO: O Segredo do Sucesso
# Esta linha trava o motor de compilação em Janeiro de 2024, muito antes do Python 3.14 existir!
p4a.branch = v2024.01.21

[buildozer]
# 5. Configurações de Log
log_level = 2
warn_on_root = 1