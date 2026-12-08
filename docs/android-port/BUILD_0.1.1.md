# Kirby Android 0.1.1 — base nativa por ABI

- Gradle compila `libkirby.so` via CMake/NDK para `arm64-v8a` e `armeabi-v7a`.
- Versão incrementada para `0.1.1` (`versionCode 2`).
- Workflow GitHub Actions compila e verifica as duas bibliotecas no APK.

**Limite:** os fontes C/Assembly do KNIDL ainda não estão ligados ao runtime. A biblioteca continua contendo a base de memória GBA e JNI de status. Isso prepara a compilação por ABI, mas não torna o jogo executável. Ainda é necessário portar BIOS, registradores, interrupções, DMA, vídeo, áudio e entrada antes de chamar `AgbInit()`/`AgbMain()`.
