select market_id, sum(amount_cents) as sales_cents
from read_parquet(?, hive_partitioning = true)
where month_id = 3
group by market_id
order by market_id;
