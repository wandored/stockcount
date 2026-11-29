# STOCKCOUNT

StockCount is a flask webapp i created to use as a daily inventory for high value
items.  Many restaurants count high value proteins like steaks, chicken and seafood
on a daily basis to watch for theft and general waste.  StockCount will give
the manager instant results of their count 

Development requires Python 3.12. The Docker image uses Ubuntu 24.04 and installs
the pinned dependencies from `requirements.txt` in a virtual environment.
To refresh the pins while retaining existing versions where possible, run:

```sh
uv pip compile requirements.in --python-version 3.12 --output-file requirements.txt
```

To rebuild the theme assets, use Node.js 20.19 or newer:

```sh
cd stockcount/static/assets
npm ci
npx gulp
```

The legacy theme currently emits Sass and Autoprefixer deprecation warnings.
