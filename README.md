# Claude 360 (não oficial)

Cliente de chat com o Claude para Xbox 360, em 1280x720. Projeto pessoal, sem vínculo com a Anthropic ou a Microsoft.

## Controle

| Botão | Ação |
|---|---|
| D-pad / analógico esquerdo | mover no teclado |
| A / X / Y | digitar / apagar / espaço |
| LB / RB | maiúscula / acentos e símbolos |
| LT / RT | rolar a conversa |
| START | enviar |
| BACK | histórico (A abrir, X nova, Y apagar, B voltar) |

## O que precisa

1. Xbox 360 **RGH/JTAG** (ou devkit). Console original não roda.
2. **XDK** num PC Windows. Ele é da Microsoft, licenciado a desenvolvedores, e **não** vem neste zip.
3. **Chave da API da Anthropic** (console.anthropic.com). É paga e separada da conta do app Claude.
4. Um aparelho na mesma rede Wi-Fi rodando o proxy (o Android serve).

## Pelo celular: GitHub + Codespaces

1. Crie um repositório **privado** e abra um Codespace nele.
2. Arraste/envie o `claude360.zip` para o Codespace (menu do explorador > Upload).
3. No terminal:

       unzip claude360.zip && cp -r claude360/. . && rm -rf claude360 claude360.zip
       make test e2e shots
       git add -A && git commit -m "Claude 360" && git push

4. Veja as telas em `build/shots/`. O GitHub Actions repete isso a cada push.

## Proxy no Android (Termux)

    pkg install python git
    git clone https://github.com/SEU_USUARIO/SEU_REPO && cd SEU_REPO
    export XBOX_TOKEN=uma-senha-sua
    export ANTHROPIC_API_KEY=sua-chave
    python proxy/server.py

Descubra o IP do celular nas configurações do Wi-Fi. Mantenha o Termux aberto.
O Codespaces **não** serve como proxy para o console: as portas dele são só HTTPS.

## Gerar o default.xex

O GitHub Actions comum **não** compila `.xex`, porque não tem o XDK.

- Num PC com XDK: rode `xdk\build_xdk.bat`.
- Ou registre esse PC como self-hosted runner com o rótulo `xdk360` e rode o workflow manualmente.

Copie `default.xex` e `config.txt` para uma pasta do console, edite o `config.txt` com o IP do proxy e a mesma senha, e abra pelo Aurora ou FreestyleDash.

## Estado do projeto

- Testado no Linux: interface, teclado, histórico, rede com o proxy em modo demo.
- **Não testado**: compilação com o XDK e execução no console (`src/main_xdk.cpp`, `xdk/build_xdk.bat`).
- A chamada real à API não foi testada (sem chave).
- O tráfego Xbox → proxy não é criptografado: use só na rede de casa.
