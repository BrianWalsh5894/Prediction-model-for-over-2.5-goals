"""
Download the latest Bzzoiro xG and put it in the database + National League file.
Run automatically by weekly_predict.py --group eu_upper. Run it yourself before
predicting the National League:
    python update_bzzoiro.py
"""

import download_bzzoiro
import import_bzzoiro_xg


def main():
    download_bzzoiro.main()
    import_bzzoiro_xg.run(apply=True)


if __name__ == "__main__":
    main()
