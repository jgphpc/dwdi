SELECT ts,value,gpu_id FROM sma.ldms_data WHERE
ts BETWEEN '2025-02-18T14:00:00' AND '2025-02-18T20:00:00' AND
hostid='3027' AND
measurementtypeid='496' AND
gpu_id='3'
ORDER BY ts
