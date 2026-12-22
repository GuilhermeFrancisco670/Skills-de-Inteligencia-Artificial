name: sprite-tech
description: "Pós-processamento determinístico de assets 2D. Use para transformar imagens brutas de IA em sprites engine-ready: chroma key, grid, paleta, pivot, folha e manifest."
Sprite Tech
E6 — Normalização (sempre por código, nunca por prompt)
python tools/assetkit.py normalize --in raw/<arquivo>.png \
--style contracts/style_bible.json --spec contracts/<asset>.json \
--out assets/<familia>/<id>_sheet.png
O script faz: fundo magenta → alpha 0 | bbox | escala ÚNICA da animação | pivot |
gutter de segurança | quantização na paleta travada | alpha binário | concatenação.
E8 — Empacotamento
Preencha contracts/manifest.json: key estável, path, grid, frames, fps, loop,
pivot {x,y}, display_size e collider SEPARADOS da resolução da imagem.
python tools/validate.py manifest contracts/manifest.json
Gere preview: python tools/assetkit.py preview --in <sheet> --spec <spec> --out previews/<id>.gif
Regras
Se o normalize falhar por "frame vazio", a geração falhou: devolva ao asset-generator.
Nunca ajuste arte "no olho" para passar no QA.
