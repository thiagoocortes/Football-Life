# Copa da Zoeira — pacote experimental

16 equipes aprovadas, personagens adultos fictícios, escudos SVG originais, paletas e slogans. Atributos esportivos equivalentes por posição, sem símbolos partidários oficiais.

## Gerar

Instale Python, Pillow e CairoSVG (requer Cairo no sistema). Execute `python -m pip install Pillow CairoSVG` e `python scripts/generate_pelada.py`.

O pacote sai em `dist/pelada/default`. Faça backup de `databases/default` de uma instalação de teste antes de substituí-la pelo pacote. Não use em saves existentes. O banco original permanece intacto.

Uniformes são protótipos de textura UV recolorida. Slogans ainda não aparecem na interface. Modelos 3D, animações, estádios e técnicos exclusivos ainda não implementados. Validar partidas, liga, carreira e licenças dos recursos herdados antes de distribuir.
