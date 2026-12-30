## Faithfulness / localisation per method (Tables 4.6.1, 4.7.1)

| method    |   ('deletion_auc', 'mean') |   ('deletion_auc', 'std') |   ('insertion_auc', 'mean') |   ('insertion_auc', 'std') |
|:----------|---------------------------:|--------------------------:|----------------------------:|---------------------------:|
| gradcam   |                     0.2073 |                    0.1566 |                      0.7001 |                     0.1411 |
| gradcampp |                     0.2064 |                    0.1543 |                      0.6952 |                     0.1473 |
| lime      |                     0.1859 |                    0.1677 |                      0.685  |                     0.1353 |
| scorecam  |                     0.276  |                    0.2101 |                      0.6652 |                     0.1532 |

## Method agreement, Spearman (Table 4.6.3)

| method                   |   mean |    std |
|:-------------------------|-------:|-------:|
| agree:gradcampp~lime     | 0.3446 | 0.1833 |
| agree:gradcampp~scorecam | 0.6885 | 0.2248 |
| agree:gradcam~gradcampp  | 0.8912 | 0.1118 |
| agree:gradcam~lime       | 0.3455 | 0.1811 |
| agree:gradcam~scorecam   | 0.6747 | 0.2506 |
| agree:scorecam~lime      | 0.3362 | 0.2119 |

## Correct (1) vs wrong (0) predictions

|                  |   deletion_auc |   insertion_auc |
|:-----------------|---------------:|----------------:|
| ('gradcam', 0)   |         0.2577 |          0.644  |
| ('gradcam', 1)   |         0.1877 |          0.7219 |
| ('gradcampp', 0) |         0.2522 |          0.6324 |
| ('gradcampp', 1) |         0.1886 |          0.7196 |
| ('lime', 0)      |         0.2182 |          0.645  |
| ('lime', 1)      |         0.1734 |          0.7006 |
| ('scorecam', 0)  |         0.323  |          0.5855 |
| ('scorecam', 1)  |         0.2577 |          0.6963 |

## Per KL grade

|                  |   deletion_auc |   insertion_auc |
|:-----------------|---------------:|----------------:|
| ('gradcam', 0)   |         0.2536 |          0.6562 |
| ('gradcam', 1)   |         0.2891 |          0.5766 |
| ('gradcam', 2)   |         0.2975 |          0.7021 |
| ('gradcam', 3)   |         0.1289 |          0.7478 |
| ('gradcam', 4)   |         0.0672 |          0.818  |
| ('gradcampp', 0) |         0.2334 |          0.6479 |
| ('gradcampp', 1) |         0.2947 |          0.5751 |
| ('gradcampp', 2) |         0.2872 |          0.7048 |
| ('gradcampp', 3) |         0.149  |          0.7313 |
| ('gradcampp', 4) |         0.068  |          0.8168 |
| ('lime', 0)      |         0.1487 |          0.6199 |
| ('lime', 1)      |         0.2252 |          0.5887 |
| ('lime', 2)      |         0.3209 |          0.697  |
| ('lime', 3)      |         0.1751 |          0.7325 |
| ('lime', 4)      |         0.0598 |          0.7872 |
| ('scorecam', 0)  |         0.4498 |          0.6046 |
| ('scorecam', 1)  |         0.3611 |          0.5284 |
| ('scorecam', 2)  |         0.3656 |          0.6491 |
| ('scorecam', 3)  |         0.1386 |          0.7405 |
| ('scorecam', 4)  |         0.0648 |          0.8037 |

## Weight-randomisation sanity check, Spearman vs trained Grad-CAM (Table 4.6.4; LOW = good)

| randomised   |    mean |    std |
|:-------------|--------:|-------:|
| all          |  0.0259 | 0.1577 |
| head         | -0.233  | 0.4921 |

