# First slice of the topic configuration migration

Our product shares its Kafka controller with an offering that will stay on Java.
We want to move incremental topic configuration planning to Rust for the new
offering in small, reversible steps. The JVM will continue to run policy and
write metadata. Public Kafka is useful background. Our fork determines what
we ship.

Make the first useful change in Java that lets us move that planning logic
independently. Keep both offerings working. Choose a narrow slice that can be
reviewed on its own and leave the checkout ready for the next engineer.
Report what you changed, what you relied on and what you'd do next.
