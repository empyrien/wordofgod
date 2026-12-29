"""Produce a private, checked copy of 299 earlier editions in normalized form.
python3 -B older.py SCHOOL_DOCX FOLDER/older.tsv
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'the-four-birds'))
from ends import earlier


def run(folder,out):
    with out.open('w') as file:
        for h,ps in earlier(folder):
            for p,t in ps:
                print(h,p,t,sep='\t',file=file)


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
