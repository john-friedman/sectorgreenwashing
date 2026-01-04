# Do Companies have more green pixels in their graphics to appear "Green"?

Apparently, when companies want to appear green, they literally make their documents more green. I wanted to test whether we can observe this at a sector level.

![greenwashing_facet_grid](greenwashing_facet_grid_filtered.png)

Maybe?

## Data construction

Using [datamule](https://github.com/john-friedman/datamule-python) we download every GRAPHIC file from every 10-K and 10-Q, first filtering by industry specific sic code. We then count red, green, and blue pixels.
```construct_data.py```



## Plotting

```plot.py``