name: engine-integrator
description: "Integração de assets 2D na engine e aceite final. Use depois do QA pass para importar, configurar filtro/pivot/animações e validar o asset dentro do jogo em zoom real."
Engine Integrator
E8/E9 — Import
Godot 4: AnimatedSprite2D + SpriteFrames; textura com filter Nearest; import sem compressão lossy.
Unity 2D: Sprite Mode Multiple, Filter Mode Point, Compression None, PPU = grid_unit_px.
Phaser 3: config pixelArt:true; load.spritesheet(key, path, {frameWidth, frameHeight}); anims.create.
Regras
Contrato de chaves: o código referencia manifest.assets[].key. Trocar a arte NÃO muda a key.
Resolução da imagem ≠ display_size ≠ collider. Nunca derive colisão do tamanho do PNG.
Nomes de animação = nomes de estado da máquina de estados (idle, walk, run, attack, hurt, death).
Rode o jogo no zoom real e capture screenshot/GIF: essa é a evidência do gate G3.
Depois do swap de arte, repita o teste de gameplay (regressão): colisão, pivot, timing.
