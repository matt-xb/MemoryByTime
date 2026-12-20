"""Explicit model download; all embedding and ranking happens locally."""
from functools import lru_cache
from hashlib import sha256
import json
import os
from pathlib import Path
import tempfile
from urllib.request import urlopen

import journal


REV = '761b726dd34fb83930e26aab4e9ac3899aa1fa78'
FILES = {
    'tokenizer.json': '0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39',
    'onnx/model_quantized.onnx': 'f80102d3f2a1229f387d3c81909990d8945513e347b0eab049f7de3c6f98c193',
}


def verify(path, digest):
    journal.regular(path)
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError('Model checksum mismatch')


def download(folder):
    folder.mkdir(mode=0o700, exist_ok=True)
    journal.regular(folder, directory=True)
    for name, digest in FILES.items():
        path = folder / Path(name).name
        if not path.exists():
            url = f'https://huggingface.co/Xenova/multilingual-e5-small/resolve/{REV}/{name}?download=true'
            with urlopen(url, timeout=120) as response:
                body = response.read(130_000_000)
            if sha256(body).hexdigest() != digest:
                raise ValueError('Download failed verification')
            with path.open('xb') as f:
                f.write(body)
        verify(path, digest)
    return {'verified': len(FILES), 'revision': REV}


@lru_cache(maxsize=1)
def encoder(folder):
    try:
        import numpy as np
        import onnxruntime as ort
        from tokenizers import Tokenizer
    except ImportError as exc:
        raise ValueError('Install requirements-semantic.txt first') from exc
    journal.regular(folder, directory=True)
    for name, digest in FILES.items():
        verify(folder / Path(name).name, digest)
    tokenizer = Tokenizer.from_file(str(folder / 'tokenizer.json'))
    tokenizer.enable_truncation(max_length=512)
    options = ort.SessionOptions()
    options.intra_op_num_threads = 2
    model = ort.InferenceSession(str(folder / 'model_quantized.onnx'), options, providers=['CPUExecutionProvider'])

    def encode(text):
        tokens = tokenizer.encode(text)
        inputs = {'input_ids': tokens.ids, 'attention_mask': tokens.attention_mask, 'token_type_ids': tokens.type_ids}
        feed = {x.name: np.array([inputs[x.name]], dtype=np.int64) for x in model.get_inputs()}
        # Single unpadded sequence: mean pooling over all active tokens.
        vec = model.run(None, feed)[0][0].mean(axis=0)
        return (vec / np.linalg.norm(vec)).tolist()
    return encode


def cache(root):
    path = root / '.vectors.json'
    if not path.exists():
        return {}
    journal.regular(path)
    data = json.loads(path.read_bytes())
    return data['vectors'] if data['revision'] == REV else {}


def key(row):
    return sha256(row['text'].encode()).hexdigest()


def build(root, folder, records):
    encode = encoder(folder)
    old, vectors = cache(root), {}
    for row in records:
        k = key(row)
        if k not in vectors:
            vectors[k] = old[k] if k in old else encode('passage: ' + row['text'])
    with tempfile.NamedTemporaryFile(dir=root, delete=False) as f:
        temp = Path(f.name)
    try:
        temp.write_text(json.dumps({'revision': REV, 'vectors': vectors}), encoding='utf8')
        os.replace(temp, root / '.vectors.json')
    finally:
        temp.unlink(missing_ok=True)
    return {'total': len(vectors), 'embedded': len(vectors.keys() - old.keys()),
            'removed': len(old.keys() - vectors.keys())}


def similarities(root, folder, rows, query):
    encode = encoder(folder)
    vectors = cache(root)
    q = encode('query: ' + query)
    result = {}
    for row in rows:
        vector = vectors.get(key(row)) or encode('passage: ' + row['text'])
        result[row['ref']] = sum(a*b for a, b in zip(q, vector, strict=True))
    return result
