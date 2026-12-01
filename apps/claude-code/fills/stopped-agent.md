An agent that stops answering partway is ended by the client within about ten minutes, and its
dispatch comes back as an error whose whole text is `[Request interrupted by user for tool use]`.
While the caller is still running, that is never the user: their interrupt would have stopped the
caller too. It is an agent that stopped answering.
