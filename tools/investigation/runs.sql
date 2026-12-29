-- Interpret the fixture's two reports as evidence for the refresh invocation.
-- Look only for whole, direct withdrawals of these particular sources.
SELECT e.event, e.source, e.source_revision, '--work' AS invocation,
       w.event AS withdrawn_by
FROM events e
LEFT JOIN entries a ON a.event=e.event
LEFT JOIN replies w ON w.target=e.event AND w.relation='withdraws' AND w.part IS NULL
WHERE e.kind='receipt' AND e.source IN ('run/1','run/2') AND e.source_revision='v1'
  AND ((e.source='run/1' AND a.action='assess' AND a.reason='Ran scan.py --work on batch A.')
       OR (e.source='run/2' AND e.body='Second run of scan.py --work on batch A.'))
