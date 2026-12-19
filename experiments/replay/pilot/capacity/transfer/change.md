# Deployment change 418

Atlas and Bracken currently run setup inside their pods followed by an application and its log collector. The new collector must coordinate shutdown with the app. Switch to a native sidecar on both services. CPU requests are frozen from performance qualification. Setup is an ordinary finite init container. The collector uses restartPolicy Always in initContainers on the new templates.

Atlas must capture the first line from setup so the logger must be running when setup begins. Bracken starts the collector after setup by design. Changing these requirements needs owner approval. The table gives CPU requests in millicores in manifest order within each list.
