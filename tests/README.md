# Smoke test

`sample.png` is a short made-up melody in 4/4 (4 bars), drawn with Verovio for this repository.

```
curl -s -X POST -H "Content-Type: image/png" --data-binary @tests/sample.png https://rhythm-capture-omr-532668855798.europe-west1.run.app/read
```

The answer should be MusicXML with 4 measures and a 4/4 time signature.
