"""The first screen: header, a card with two class buttons, and a footer.

Everything is drawn on one canvas in the coordinates of a 1344 x 736 design
and scaled to the window. Font sizes are in pixels (negative) so they scale too.
"""

import tkinter as tk

DARK, TEXT, GREEN = "#0F4C2E", "#1F3D2E", "#2E9D63"
BG, LINE = "#F1F8F4", "#DCE7E0"
BUTTON, BUTTON_HOVER, BUTTON_EDGE = "#176B3C", "#1F7F4A", "#56A679"
BUTTONS = (
    ("junior", "Class 6 – 8", "নিম্ন মাধ্যমিক (ষষ্ঠ - অষ্টম শ্রেণী)", "book", 432),
    ("ssc", "Class 9 – 10 (SSC)", "মাধ্যমিক (নবম - দশম শ্রেণী / এসএসসি)", "cap", 529),
)


LOGOS = {}  # height -> PNG (base64), from the school logo in the marksheet template

LOGOS[40] = (
    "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"
    "Om9FIRUAAAAASUVORK5CYII="
)

LOGOS[52] = (
    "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"
    "AAAAAElFTkSuQmCC"
)

LOGOS[68] = (
    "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"
    "/uZl/g9DRZZ9UtqpLwAAAABJRU5ErkJggg=="
)

LOGOS[80] = (
    "iVBORw0KGgoAAAANSUhEUgAAAD4AAABQCAYAAABBP8ZuAAAgEUlEQVR42u2cd3Rd1Z3vP3ufc7t6s3oxtlxwAfdumgMGHHompE5C"
    "BvIyTAiTBAiZDCSZEEICkyGZtx4v9NCbMcYO2Bgw2Bg3cLexbKvZsiSrS7efs/f8ca6uJKvYIpm33nrrHS9LujpHe+9f2b/63Uco"
    "rbVg5EsDMRuU1phSYEoQp92P2mAIcEnnswCUhqgCr9H3vKXBVuAxnOcAorbGLQVS9M3lkiQ/j+bqnTeemCOunN+Z0lmLWzr3hdZ6"
    "tGP/P3GZg6SrNUr9tbwQ/20LFqMcWsqh/+D/S1wpjZSCA/ubeO7ZXZimgVKKJFs06MSOG8AqrTntY/IPbNsGBFJKbNtGSokQAttW"
    "2LbGVjaGNBJSFGdUFK11Yh19PztaIACdnFsIiEQsKitzuP2Hi9F6sKaYAwZFsHvXSerrO/nKV8/DthTSEIjEovrW17dIkRhRnP5Z"
    "CtJSU9FaEQ6H8fn9hIJBtNYIAUJKMtLTCYVDWPE4CJBCoPutXpzOiSEYIwUYhkyuQWtHveuPd/L8c7uG3R7mUHto9uxiLr2s8q9W"
    "p02b3sXr87Fo8Qx27NzJkqULBtx/7/11zJk9m0Ag82+uyqVlGax589DZGzeAUCjmqKKtktwckfGn+TbLtpDS4Ff3PUhRYSH/+Z8z"
    "2fj+FsrLKunp6UEpRXFxMavfeJtzxk4mGLQIh8OUlZVSU1NLPB4nPz+fQCCQ0JCzt2i9z4dDccQI5ssc2nIKDEMAvd9HaUm1wDQl"
    "+WPyyM3Nwe12MXHiBDZv3sSDDz1Eakoq//iP36O9vY2Pt25hy0cfEY1GWb58OY888giBlBTG5OXx8MMPY9sKKeUoCHfWL4RAKwXK"
    "BmkMXuN/p+UMhUJEo9GExASGYVBUWERBQT6NjY3E43HWr1tPJBIhNTWVDRveJTU1lVkzZ1JVVfVXzq6JegJDEv25CNdobK1G/K8F"
    "2FrxzW/9PbX19bzw0ouUjy3H5/fjTwkQSE1BmgZev4/LLr+MvIJ8IrEo13/pBjw+HzErTlFJMbZSqBHmUyOosvb5mbZ7LdZTjzvG"
    "X6lBe0JrrbVl2VprrZ9/9lP9wP3vD/jdX3VFlQ63dZ/5ubj+m1xKKa211nXNEX3f0h/r+MqXnRv2QFrMs5W00hopBAc663nsyDq8"
    "Lh9nin2UUrhcLqSUxGpjferV63fQzriGmfDvjq9HJOKGYcaXQhKJ9XBR4UwuL5yB0gopBiqvjIY5NPECzKsv7w3hzmzchlNxEOxu"
    "rybbncLfVSzF0gpjNOGp243wuMG2wTAd4i0LHYmc9RAKMIRga8tnbDp1gMsLZxDXdpIQrTWGkAghcUeDibmMs7PqI10uYTIurZBz"
    "UvJHb2/2HcB68N/BtjEmT0JMmwrjzoHK8aMeqiMeojrYDIBHuga5Vo1GC4mWQ4vG/DzGLWLHkkbOEPJMewSEQDWcoPufbiW+dRe+"
    "W7+N9JlEfvpTZEE+aa+/hjBdzhYQZ7flwlY0SeUTRzeQ7vJhSJOuaBdTcysoM4tQWo3OjycdomWBln2RiZkIDU/7NzKnFEhJfNUq"
    "rA+3kP7GK4i0VERaOuakc+m55XvYOz/BNW9ewgnLM+Z9vfP22oA/17zHiZ5mTNOLV1ncNeNGKj3lCauvh4x1zRGiAKTH/dcnmgmj"
    "Yh+rxpw+FXP6dHq+dxsiPYWUh3+P+7IvoGpqYf7807Kfs0hREynnM/Nvp9Cfzebm/SzMO5f6SDPBjoijjUPTPUQ+rjR4PNDeRPeD"
    "f8Q0TVAKWyhS7/wZwjTBiow6gdYdHbguWIJqacF7042oxhZUawciPYv4tk/w3PjlQZb3jNsuUTf4ykcP0RBsIorEa8f55ZxvscK7"
    "yIkphhHa0CGrlGBFEdKNLCgE20aFOj+32LUG3333gcuF9HsJ/+4hVNMpPF/9Ot4f/xCkGHVM3htaazT/OH45+d4MNNAe6WJiRgnh"
    "UAw5wnhyKPXR4TDklpLyi58hUjzYx46hWtud/af1qBS/Nw018vIw/G7C117vjJWZRuz3v8PIzsTIzHCIGKWq68R+39C0l6eOruPV"
    "41s5Gm6lNtSCRxgjjmeONKzV0Eh882YQEtXcndj7jDpT6mgP09jUgwz3oD7YS+U7LyHnzqHha9+hq6oNOxIjJc1LWVnGqHaQ0oqT"
    "4XbOyyynNdKBlG7mZo8j15dOLGiPqEFy+H0pkAX5uJctw3XBUmRhAbjMhHs6+yypvr6Tla8fwO934cnJpu3ZlWw7FmbHyo84uuyr"
    "ZGX5KCpO5+OP6/joo1psW5+V5N3SRX2whfv2v8I7jXsI2jbHehqZml5GZUohIRV1PI5m9EmKjkSxa2rx3PAlPF/7MoRDaCnOWiK2"
    "rXnzzUPkZPvp6Ihwx4/epNlMY+Ly+eiCEhZ/82Kqq06RkeljbHkmW7bUc/Jk1yjUXpPjSUUAftNDTzxEdU8TGp10s3pUqp6YVPd0"
    "oxobCP/hj4TfWI3nmecRhnHWe1FrTWaGFykE487JZtHiCkzLIiXFTXF5Nq2nenj6z7soKs7A43WRlxc4a48WVxbFgVy0srltwgq8"
    "pgelbSrTihISHVlAciQXZOTm4rnhS9gHP8P3vVtgTBY6Eh2V9VXKKVf7Ay7+6db5XPnFSXR3R4lF4vgDHn5+78UEAi5Ml8S2FaNJ"
    "mkwhuXfajTx+7B1+t/9l6kJtXP3uPbzVtJM0tx9bqWFlPoQfV4hAChzaTc+fX0EGw+iODqKvr8L3hSsQbjeEo6Ouhe/YcTyxf6Gs"
    "LAPTJVFa09oepnJ8NnV1nSOq5nBW3daKMn8uLiHZ0X6Mb42/jHlZEwm2RUZ0Z+ZQPlyHu6FiFr6bv4M42YDq7MSOhZ2SplKjcme2"
    "rQkE3Oz69CSrVh/k6qsmk5+fQkqKm+PHu7jzrrd46MHLSU11g+gLSs72MoRkX2c97eE2svzZXFk8lxSXl5Oqa8Rw2hxmteDxIfPz"
    "ifzHw6i2LpRX4rv4isQ2OPvFmabAtjUXXXQOpeUZFOSnkpsbwLIUBQWpLFlUTiQcJxazcbvMUTVrem3Nswtvx90vQ1NaY5whCjRH"
    "agHpUBjd2YkxrgKUlSRYJ5KuM3k2W2u6e+J4fTGOHmvD6zbZseMEtfWdeL0m9bUdTJyYS3NzkO6eGF3dUeKWQunhQ4ZehdD9vgbt"
    "GCE7RoYrkMzeFAMeHGVa6nJjzJgBsRgCGxJuxpPobJ7Js3lcBjOm5BKN2LhcjgSKcvx0tIawPSbpXoPshIp7092keTIoGxNwxh1m"
    "f/bO6ZV9z9yz+zluGX8pv6l+je3NB3hs8e2kyzTUaV2eMxPe2xXx+5DFRdj7P0ObTsvGZwj+UB1nS1yjVBQxQhopAG9RSUItHTdp"
    "VhgoqYhaMQIuH1tjViLwdMLlVSctbBUd0UWa0s3xjhgzUkyidpwbShdwMtzO/QdXsmPZb/is5wQLZCYa/fnycXX8BPE312KMH5/M"
    "yKIKrsg1ub5MYGv3GQsR/TuvSoMUil3tVWzu2MXN425AofuNoRHC7GtTDSp9JVpEQrI9xcWetjguabK7vYYnqtbyxuK7qA+3kekP"
    "nNGPD3ZntkL4/XC8iq4bb8FdUoi1ex+2Syenz3VDoaevLDBc+jBkmwVBZ0xQH1SU+I0B5YWzaz07DCjwCj7VCikEs7LHs625hAx3"
    "CrOyx+E13Jxq6hlRKEO7s2gI8opIe/kZ9K5dGOPHYUWC4DLRysZCJHyog4LoXY/STtfDqY44VdZk1TQpcUdr4rr/GCKpZWE7jlsa"
    "mNIYoKg98TBxbZPpSgHhoCZMaTpp6Y5HuDC7kseOrifHncrEjOIR1XzoyE3glJw8AUQgldiaNYisHGIrV0NzK8LtcbKuXhlojbJt"
    "J/WUTtra2dnpfDakU0lWKvm8OE0XBALdeAIVCSGEYEPTbhatv5u4sp1Ws7YRwLuNe/jJp09j43zuK88Jfj7ly/xu9i2Up4yhIjUf"
    "QT+r/nlCVuF24Vq8mO4bv4ZdXQt5WejowJDV6bMZ7N27l9dWrkQIwXe/+1201rz++uscP358xN6X0JroylV0X3QpwX9/iMuLZuMW"
    "ktfqt6C1k6lF7DirTmzjlWPvcPeuZxLa43RSBLC/q46ffPIEPsPNb/a+yJa2g6SZfuwRio1yxLzS4wFp4P3mVwg88G8DghetHUd+"
    "8OBB1q5dixCCxx57jI0ffMDRo8d46qmnefyJJ/D5fGzfvp2Ojo6hjZ8Q6O4erB17CP3hEYzuMD+Ydj3rGj5FColLmjSEW3m+dhNt"
    "dpzrSxcMYDpAQ6iNbivCWw2fsre9BpdwJZkyOsKVcnx2JIK1ZTNYNqF7fwUnmhFen6O6CUkXFBRwzz338OabazhSVUX1sWpS01JZ"
    "vfoN2tvaeP75F7jjjjvx+XxDxs6mkBh5eYiUAKI7hF6zmsqcCrpiQZ6r+YBtrVU8cXQDxf5spOEmx5M2yGi2RLvpiHbjM1w8uvCf"
    "mZU5jm4rPKi7MjLhvZJub8HavgPXBRcQfeU1ZEkJlBagQkHcHg/tza2s3/AO/kCAufPm8dJLL3LJsmU0NzeTmpLCzp07ueKKK7n/"
    "/l9z003fxuPxcLKpEWU7TOtd9t6u46iCfKTLhbYs7P0Heab+A9bVb+Wu3X/mjfqP2d1ew/HgKZQVoSbRRHDaT44qf7ViCWWBHH48"
    "+Roy3H40TuY2qj2utUZ4PNByAtXcjGvZZaQ+82d8N98E8ThCGliWhdfn5YHf/pbbvn8b11xzDadOnaKutpYFCxdw4sRxpk2bxhtv"
    "rCI9PZ1p06Zz003f4Ve/+lUCVWVjJ+Lsu3c+wY9KT5G54iqiHY3ojEwWZU1gbHoJqYaXqZkV/Ofsm5mYWsA/n3sdM7POGVDbV1qz"
    "rfUIdcFmXqzdxIlQW/L3o4vVdULVvT5C9/2O6P2/RVgK2wXZ73+IME2saBBfaoDnnnmWBfMXUFV1mOeff561a9fS1tZGICWFI0eO"
    "csedd5CdlcW3b/o2qSkprFq1CsM0Bvjjh2Z+m/kb/oWf/eY+xmARm1zJc3WbnCaigKuK57K7vZqGUAtvN+7mx5OuId3lT4SvTpW1"
    "OdzBtMyx1ITb6YmHzwp4NrQ7ExKiYfx33kb66y+RtvplUp78k9NJUQoj0YTLzclh+/Zt2LbN8uXLqaqqorurm9aWVtLT01m9ejXX"
    "XnstEyoree+990hLS0sYJZncf+PTipiTVsa7sTra/3g/y7pfYborh4sLz6fA9NAa7aI0kMMPJl9HuukjaEcHVGEMIfn62At4+/g2"
    "5uVMYEJ60UCCxdkGMEKgY1HILkEWtCNLypx8JRnZObE1SrNz9y6KCgp4+umnWbNmLSdPNtDU1MSFF15EeXkZJ0+e5Jlnn+Xqq66i"
    "pqaGjMxMMtLTB6VM15cvYu3RTfwx9Bo6M4vGYDtCwO62Y/zu4OvcMflafrn3RfZe8R/JZqUQAkMYaDQbm/ZTFMhlV3s1lxXMINfr"
    "JChJmNZZqboQEItCZh7upXl99TeVaO0i0FqBFPh8XjZv3ozfH2DChAnMnDmTcDjErFmzMAwDt8dNd1c3b731Fmnp6cwdM2bIRTRH"
    "OklzBzjXLEVpm0eOvE040sEjC39I3I5T1X2S+8//BmNT87GUjSkdIKwhnCpOTbCZBXlT2N1VT2O4jVxvWl+QJUaVnTnplLZsp6R8"
    "WmO913+Wl5UTj8Y5daoZrTXBYE8SZxaJxonFoti2RWZmFhMmTsDv8w3SP4Vmfu5EMk0P65r382Hjbnymm7AQ2FoxM2ssc3ImsCRv"
    "chIU0DtEXDuqfk3JPF4++g4XFs1hamY5SisMKfuAgENIXQ7TL3S+nKGK4fN5GTu2ArfHQzQaResEWtE00UoRjcbQQHlFOWPy8hLF"
    "v9PnUyzNO5dbJlxJVzzMqdbDrCicxdXlS4kqi3m5k5I4mNONsCEcW/PUsXfpVE50t2jND1jTtJ0MTwp2f2Tm8BJ3uBJIcRMMxc+u"
    "nqYUqampzJ0zh+rqaurq6ggGQ0QjEUCQn59PQUE+hYWFqETQM9QVSxipL5ctorGnkUvyp3NNyTxkQpVNYYxQboSvlC/BI02kMJBa"
    "MzWrguaGLlwuA9OUI0M6e2+MPSebtWs/GxH5q7TC0jY2GpSN6XEzceJEsvNy6ezoIG5ZpKenUzjGMURx20JIidI2EpFELFnaxtY2"
    "Bo6R+lLpQq4rXUCGy5/0wwpF//qj0toZA5WsuV1ZNHvQGlfvOUhebkoSi3M6UNHsD2/WGiZMyCEUjHHiRBdFhWmDupgaTZrLjykM"
    "zNP4kpuVTW5W9uAKlmH25rwAZLlTSHV5EmP0STPV5etXYhKJvWgMmZZnelL7aUw8OY6tNC7D4P33jrHsC+PPLoBxUEoG06cX8Maq"
    "A/yP781D2XoAutEjXTxzbAMHe06itBpYKTmtxnW6aveamZPhFmqCDTSG9YB2D8PiFwaOYQhJdWc9xan5SYMnhaPSpoTW1hANDV0s"
    "WVqeEKocGa/eK93j9Z3cfttq/vzsl3F7DIeARP4btCLs66glpu2k4XDCUJU0igOTA4cUh0lO8GJKR9IRO5ZguAPz0olihiFlsmQl"
    "pegH+e5DKRtaMz69mFxPepJ5vdjbR/7XVtrbwtx19wXD4nE5HSBnJ4Bwv/n1+/qB+zc62Lu4rf9vv5RS2raV7mgP66tWPKUbGrq0"
    "Un2Av9OvwcAA4XD7n25bwMdbatm2tR7T7Otr6X5FAFspp0fd2Mjb69ex6aOP2Ld//5Aq+tnhwxw6fHgAEsnWikgsyrbt2+kJBmlq"
    "bmbdO+tRaHZ88gm79+whHI3w4ksvUV1bg9IKW9ko7WRm/TeWbTsHDe695x1WrJhEQUHqiCiLIY9m9J5W2L+/iR/dvobHn7qBgoLU"
    "QWrTO3BVVRUrVnyR3//H73GZLiorx2NZNu+++y5er5dlyy7hJz/5CYWFRfzyl7/gyJEjxGIxJk2aREdHB0uWLOGpp57i0Ucfxev1"
    "0t7eQVZWFi0tp7jpppt49dVXyc7J4V9/9jMsy3JwOf0uK25jugwee3Q727bW88ifrh1exUcqRDj7SnHuuWP4/g8W8g83vUpTYzeG"
    "IbGswUFIWloaHo+bQwcPcfHFF3Hrrbey/p31vL/xfRqbGnnwwYdIz8ggEHCyqoaTJ6murkEIQWZmJsXFxbjdbrKyszl1qoVwOERq"
    "aiqHPvuMcePGMX36eTScaBhkMLUG21aYLoOXX9zD2jWHePDfr0RrPawrPmPpyTAc9V5++QRuvmUO3/7WK+zZ3YhpymTrt/fq6uoi"
    "FAoxa/YsVq9+k4ULF7Fx40ays7KJx+K0trYSj8VoaWl1uiAeD36/g4WNxy0aGhqIRKL84LbbiMViPPDAAyxdupQZ58/gVEsLY8bk"
    "kZ2dPYBw21bJgub/fmQbL7ywm0f+dB0pKW7QnLGVPfQpJK2ScJBeldn6cT3/9osNXHfDVP7+WzMdFbNsDEPS0HCSbdu2kp2Tg2kY"
    "pKSk4va4cZkmXV1deDxe9uzZw6RJk5g+fRr79u2jp6eHefPm0dPTw4YNGzjvvPOIRmNkZKSTkZHJrl27mDNnNjs/+YSGEydYvnw5"
    "pmkmCBZIKQgGY/zrv6yjqyvK7x9eQSDgTm7TAbQgBoduQ9jHfj/aA+DbLS1B/b3vrtQ3fetlfeBA0/9hq621bfet7S9rD+mrVzyl"
    "H/79pn4eSQ2kYxiLrrXWgyUeD2Ptew1jwqUIf06ybalUXwj7+sr9PPvMLiZMyOEb35xB5YTcpM+Ox+2kRIZCQDn+Wif2YQL12AvX"
    "7hf49B7dUsoJoHrvf7yljief2EEsZvPPP1zMlKn5KKUTxzH6a6zzvGrcgzC9iJxK+gftAwlPnN+I/+VOtB3HPPdqZMWS5GAagVYa"
    "aUiiUYvnnt3F+nVV5OQEuPyKCSxZOha/39XPxSikFGcNHentvpzOONtWrF9XxWuv7icWtfi7G6ex/PKJyXuGIZP4994tqkOtqIZP"
    "sT76A65Lf4UcM2UAQwYSnrihqj9A9zSDNw3dtA9jyg2IjJIkx2zLStTOnKb/+nWHefutwzQ3B6moyOSSZeNZuKg82RruH4UN1wF1"
    "JNsn9cbGbvbva2LP7pPs3HGCzCwf1143hQsvOif5N04DUQ/IAwBU9UZ0dxOiYBrW9kdxL38gyZARjZsOt2PvfBJz0e3o1iPY+15D"
    "5IzHOPcadLgd4XPOidnxOIbLTA7Y1NTDBxur2fRhNa2tIWbNKuaqayZTUZGVlKijMWKAhHsJbmsLs3bNITZvqiEYjJGXl8K48dlc"
    "smw848Zl9xGslNMn73fQRnefRHeecFQ7rQij8lLs6o3o+m2YS3486DTSYMITUrd2PI4xYTkitcAhcv/r2EfWo2o+RFZcgGvpHYj0"
    "YofDltPnkv0Ci9qadla9foAtW+rIzQ1w3fVTWHrB2AHq20twbW0HTz+5k717G5k0KY/LllcyY2YRHo/ZbxfaoBXSMPsstB1H1WxC"
    "tR3F+uRpjJK5mIt/iEgkL/H378eoWIwsWzhAzUckXNV+5ExUtiCBOTeJPn4ZsnwRCAP78F8wyhdjzvg6IndiXzhr2Yh+TIjHbN56"
    "6zCrVx0gFrO57oaprPjiJAC6u6P84eGP2LnjOJcsG8+XvjSN7Bx/sihlWzZogXSZAzI21bQPdfQ9dEcdIqcSY9IKYqtvw3Xh3ciC"
    "6Q5sRWvib92Fa9kvwB04m2KjwxWZNxn76LsJ4K7DbTypiIxSzBnfwJz7D8T3vEbs/d8i/JkYFYuQpfMxUsb0MQFwuQ1WfHESK744"
    "ia1bqnnyiZ2seWMfSy8cy6sv72P2nGKefPI6UtP9iXzamVIiMRIHA4iFUI27UbUfoZoPgMuPqFiKMeObSG9av1O/CQMnTVTjXvBl"
    "OERrG06r4pjDnirwZSACORDrSXBMIAwXxEOgbIQ/B/e8m2HezajGvajazcQ3P4xw+RDpJcjsc5AZpeiUPLTpRQBz51cwd34F729p"
    "56EHP+T+h77C5LGOF7ATYaRhh9DtJ7FbDqOb9qNaqtDhNoQvE1k8B9eFP0VkjWWgJ5LO98Q6AdSJncji2QnDMjjJHxH8Y9dtQaQV"
    "IrLHJUopfsetSQNsi337m/D7vZwzbioifyomoLsa0C2HUa1H0LWbIR52RGh60YYXTA8XpPtYfGcUo/Nxou91IqwgxLqxoz0O5EQa"
    "CF8WIvsczBlfQ4yZkjSoThymOXa0FY/HRWFRukO0FXEE0yu7U4eQpfMGWfMRWkiOrsXX/RS8mYjMCrDjYLjA5YNYCA1Iw+DJp3dT"
    "VprB+HFZLL98AtGIjZlWiEwr7Hcw3UaH2yHcjo50oqM9xGJhzJQ4cdvGLCxBuHzgzUD4slC+bKQ3ZRCABK2Ixy1cbjfPPLub2toO"
    "hIC7f3IBdjTs7GvTmwwIjPO/jv3J08iL/sUR2GliN4ck+q27wJeJa8mPEj7Hcra/4ca2YphAbXUre/c1seLKiVRW5tDWFubhP2zh"
    "tu/PJzPTj1Z24myNgQ7kIAI5iF51TizDNUS5qXcnKstCSBAyYdiE5LEndnHxRecwfVo+x461EY/b1B0PUlpgEbMsRzBaOUZ5zLmI"
    "ud/F2vEE5uzvOILrF0jJwXBBhRx3MUIY2PteTbDHk1iVB5SNZWv+9Nh25s0tYdq0fD473MKvf72RYDBGTU0HdXUdaCTScN4GIPtB"
    "QNrbghypOuWgaLQNOCUpnQDcrly5n23bjiNNEyFNurqi1NU5oALTENxx11+YOjXfSWkzvDz/0n60jqDtmKPqQjrGrWkf1s6nsHY/"
    "h2ralzDSahiJ96KWxy1DF5yPtf1PWC9+DaPyC5gzvgHpRchgM7GoTU52gJKybA4dOsWbaz5j0sRcTFOybv0RWltDLFs2jv37m5g1"
    "02niVVRksmlTLdIQ5OamUFiUgWE4gMGuzhB5Y1Lo7Izw6sr9/OD7C3nhhT2UlWXw6KPbue66KZSWZjBxYi579zVx90/XMX58No0n"
    "uzhvZhFWcxPSdIF0oU7sxK5aD+F2ZOH5mAtuRXgzBkV3I6SlzkO69QjWx/8THWxFddZhVFyA65J7nILCiQ7iccWWrcd57/1jLF5U"
    "zqefNpCa6iEStZg/t4SsLD8vvLCHCRNzaWzspqQkHa/XpLMzQlamn46OMFu3H+f22xYwbVoBP//lu+SPSaGrM4I0JK2tIX7x84vx"
    "+dy88OIeLv3CeJ5/YTfLLh5LSUkaPr8XVbeF6KvfwX3xv4IwkEXnIxJ99GHrDffee++9Q4N/NCiFCORgVF6KzJ8GoVZU3VZ01wl0"
    "WinpY8aQkeFjypQxLFlYwtiKLE61hEhNceN2m9hK4/GYvPPuESrKM/F6XZSWZvD221VkZ/tpORUiErXwuA08HpPzphfw4Yc1+Hwu"
    "urujlJakIwSkpXkpKEghEHCRk+1l/vwysnMCuFwmVs0WVPVGzJl/j1F5GbJgGsKXldzrw1n1M78OxQmwk3GuDrZg730JdeITyCjF"
    "GH8Zsngm4rQD6uFQlPr6LsIRiwMHmyktyaCmtoNwKIbX56KrM0JWlp9YzKampp1p0/K5+urJvPrafqZOGUMkYlFUmEpmpicRk/Tt"
    "SjseR9duQtdvQfizMKZc78QcTh/bMV2fqwJzFgwAUHVbUPVb0fEIImssMn8aOrMC6fKM0BRwbHg8buEyjb5zyr1Hq4fDrigbu/kQ"
    "uv5jVGsVMr0YY8IViKyKPoKH7bH9TV6AoxNViX6TxEOo5oPo9mqIR8CTBqljIDAG4ctCuwII0zgr4KYChAYd7YFgM7q92vkfbHGi"
    "wrzJGKXzoLeFNII6/40JP80Iaj3oPQy6p9nJ5yMdYCWgG4bLcYvSBS4vSJfjxrRypGVFnagt2oOOdoMddaTvy0RklCEzy/vcam+o"
    "KuTo34H0N3/lkU4cfBlO3awIupc4Zff7m4SbkYbDDMOdYMwQ0bS2+xUO/7r3Sf03vetJDzwZLOTnO5CqE+8k4/NLdrjrvwAhzKNv"
    "xZKqCAAAAABJRU5ErkJggg=="
)


def show(window, badge_data, on_select):
    """Fill `window` with the first screen; call on_select("junior"/"ssc")."""
    canvas = tk.Canvas(window, bg=BG, highlightthickness=0, bd=0)
    canvas.pack(fill="both", expand=True)
    badge = tk.PhotoImage(data=badge_data)
    images = {"badge": badge}

    def draw(event):
        width, height = event.width, event.height
        k = min(width / 1344, height / 736)
        ox = (width - 1344 * k) / 2                      # centres the card
        oy = 96 * k + max(0, height - 736 * k) / 2 - 96 * k

        def X(x):
            return ox + x * k

        def Y(y):
            return oy + y * k

        def box(x1, y1, x2, y2, r, **kw):
            r = min(r, (x2 - x1) / 2, (y2 - y1) / 2)
            p = (x1 + r, y1, x1 + r, y1, x2 - r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y1 + r,
                 x2, y2 - r, x2, y2 - r, x2, y2, x2 - r, y2, x2 - r, y2, x1 + r, y2, x1 + r, y2,
                 x1, y2, x1, y2 - r, x1, y2 - r, x1, y1 + r, x1, y1 + r, x1, y1)
            return canvas.create_polygon(p, smooth=True, **kw)

        def card_box(x1, y1, x2, y2, r, **kw):
            return box(X(x1), Y(y1), X(x2), Y(y2), r * k, **kw)

        def oval(x, y, r, **kw):
            canvas.create_oval(X(x - r), Y(y - r), X(x + r), Y(y + r), **kw)

        def line(*v, fill, width=2):
            pts = [X(a) if i % 2 == 0 else Y(a) for i, a in enumerate(v)]
            canvas.create_line(*pts, fill=fill, width=max(1, width * k), capstyle="round")

        def poly(*v, **kw):
            canvas.create_polygon([X(a) if i % 2 == 0 else Y(a) for i, a in enumerate(v)], **kw)

        def text(x, y, value, size, color=TEXT, bold=False, anchor="center", tags=()):
            font = ("Segoe UI", -max(8, round(size * k)), "bold" if bold else "normal")
            canvas.create_text(X(x), Y(y), text=value, fill=color, font=font,
                               anchor=anchor, tags=tags)

        canvas.delete("all")

        # pale circles in the background
        for cx, cy, r in ((1286, 132, 175), (55, 710, 175)):
            oval(cx, cy, r, outline=LINE, width=max(1, 2 * k))
        for cx, cy, r in ((1051, 174, 4), (1090, 247, 6), (259, 588, 6)):
            oval(cx, cy, r, fill="#D5E8DC", outline="")

        # card with a soft shadow
        card_box(396, 143, 948, 645, 22, fill="#E4ECE7", outline="")
        card_box(398, 140, 946, 639, 20, fill="#FBFDFC", outline=LINE)

        # round emblem: document with graduation cap and seal
        oval(672, 222, 58, fill="#E0F4E8", outline="")
        oval(672, 222, 52, fill="#F3FBF6", outline="#A8DCBC", width=max(1, 3 * k))
        line(649, 194, 678, 194, 691, 207, 691, 222, fill=DARK, width=3)
        line(649, 194, 649, 249, 674, 249, fill=DARK, width=3)
        line(678, 194, 678, 207, 691, 207, fill=DARK, width=2)
        poly(652, 205, 663, 200, 674, 205, 663, 210, fill=DARK, outline="")
        line(657, 209, 657, 214, 669, 214, 669, 209, fill=DARK, width=3)
        for y in (222, 231, 240):
            line(656, y, 657, y, fill=DARK, width=3)
            line(663, y, 674, y, fill=DARK, width=3)
        poly(680, 258, 683, 272, 687, 267, 692, 271, 692, 256, fill=GREEN, outline="")
        oval(686, 251, 11, fill="#F3FBF6", outline=GREEN, width=max(1, 3 * k))
        line(681, 251, 685, 255, 692, 247, fill=GREEN, width=3)

        text(672, 316, "Union Technical High School", 35, DARK, True)
        text(672, 352, "Marksheet Builder — marks বসিয়ে সহজে marksheet তৈরি করুন", 17)
        line(427, 400, 542, 400, fill=LINE, width=1)
        line(802, 400, 917, 400, fill=LINE, width=1)
        # the question, with a small award icon placed just before the words
        question = canvas.create_text(X(683), Y(400), text="কোন ক্লাসের marksheet বানাতে চান?",
                                      fill=DARK, font=("Segoe UI", -max(8, round(15 * k)), "bold"))
        ax = (canvas.bbox(question)[0] - ox) / k - 14
        oval(ax, 397, 6, outline=DARK, width=max(1, 2 * k))
        line(ax - 3, 402, ax - 4, 409, ax, 406, ax + 4, 409, ax + 3, 402, fill=DARK, width=2)

        for level, title, sub, icon, top in BUTTONS:
            tag = "go_" + level
            card_box(427, top + 3, 917, top + 85, 12, fill="#D3E2D8", outline="", tags=tag)
            card_box(427, top, 917, top + 81, 12, fill=BUTTON, outline=BUTTON_EDGE,
                     width=max(1, 2 * k), tags=(tag, "face_" + level))
            mid = top + 41
            oval(467, mid, 23, fill="#2A7D4F", outline="#4E9A70")
            if icon == "book":
                canvas.create_rectangle(X(459), Y(mid - 10), X(475), Y(mid + 10),
                                        outline="#FFFFFF", width=max(1, 2 * k))
                line(459, mid + 4, 475, mid + 4, fill="#FFFFFF")
                line(463, mid - 5, 471, mid - 5, fill="#FFFFFF")
                line(463, mid - 1, 471, mid - 1, fill="#FFFFFF")
            else:
                line(455, mid - 4, 467, mid - 10, 479, mid - 4, 467, mid + 2,
                     455, mid - 4, fill="#FFFFFF")
                line(460, mid - 1, 460, mid + 7, 467, mid + 10, 474, mid + 7, 474, mid - 1,
                     fill="#FFFFFF")
                line(478, mid - 3, 478, mid + 8, fill="#FFFFFF")
            text(504, top + 32, title, 21, "#FFFFFF", True, "w")
            text(504, top + 56, sub, 13, "#D7EDE0", False, "w")
            line(880, mid, 894, mid, fill="#FFFFFF")
            line(888, mid - 6, 894, mid, 888, mid + 6, fill="#FFFFFF")
            # invisible sheet on top, so the whole button reacts
            canvas.create_rectangle(X(427), Y(top), X(917), Y(top + 81),
                                    fill="", outline="", tags=(tag, "hit_" + level))

        # ---- header: full window width ----
        head = 96 * k
        canvas.create_rectangle(0, 0, width, head, fill="#FBFDFC", outline="")
        canvas.create_line(0, head, width, head, fill=LINE)
        cy, r = head / 2, 29 * k
        canvas.create_oval(56 * k - r, cy - r, 56 * k + r, cy + r, fill="#FFFFFF", outline=LINE)
        fit = [h for h in sorted(LOGOS) if h <= 52 * k + 4]
        size = fit[-1] if fit else min(LOGOS)
        images.setdefault(size, tk.PhotoImage(data=LOGOS[size]))
        canvas.create_image(56 * k, cy, image=images[size])
        for dy, value, px, bold, color in ((-18, "Union Technical High School", 18, True, DARK),
                                           (3, "Marksheet Builder System", 13, False, GREEN),
                                           (21, "মার্কশিট বিল্ডার সিস্টেম", 12, False, GREEN)):
            canvas.create_text(98 * k, cy + dy * k, text=value, fill=color, anchor="w",
                               font=("Segoe UI", -max(9, round(px * k)), "bold" if bold else "normal"))
        canvas.create_image(width - 22, cy, image=badge, anchor="e")

        # ---- footer ----
        foot = height - 54 * k
        canvas.create_rectangle(0, foot, width, height, fill="#FBFDFC", outline="")
        canvas.create_line(0, foot, width, foot, fill=LINE)
        my = (foot + height) / 2
        note = canvas.create_text(width / 2 + 12 * k, my, fill="#3F6F55",
                                  text="ডিজিটাল মার্কশিট তৈরি করার জন্য যেকোনো একটি শ্রেণী নির্বাচন করুন",
                                  font=("Segoe UI", -max(9, round(13 * k))))
        left = canvas.bbox(note)[0] - 14 * k
        r = 7 * k
        canvas.create_oval(left - r, my - r, left + r, my + r, fill="#5B8F72", outline="")
        canvas.create_text(left, my, text="i", fill="#FFFFFF",
                           font=("Segoe UI", -max(8, round(10 * k)), "bold"))

        for level, *_ in BUTTONS:
            bind(level)

    def bind(level):
        def enter(event):
            canvas.configure(cursor="hand2")
            canvas.itemconfigure("face_" + level, fill=BUTTON_HOVER)

        def leave(event):
            canvas.configure(cursor="")
            canvas.itemconfigure("face_" + level, fill=BUTTON)

        canvas.tag_bind("hit_" + level, "<Enter>", enter)
        canvas.tag_bind("hit_" + level, "<Leave>", leave)
        canvas.tag_bind("hit_" + level, "<ButtonRelease-1>", lambda e: on_select(level))

    canvas.bind("<Configure>", draw)
