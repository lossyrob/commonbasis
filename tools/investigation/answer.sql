-- Keep the original observations visible when a proposed use loses support.
SELECT r.event, r.source, r.invocation, r.withdrawn_by, :use AS requested,
       EXISTS (SELECT 1 FROM comparable c
               WHERE c.event=r.event AND c.requested=:use
                 AND c.withdrawn_by IS NULL) AS supports_under_rule
FROM runs r ORDER BY r.event
