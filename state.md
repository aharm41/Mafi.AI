# GameState Specifications

## InputParam specification

### HumanPlayers:

Dictionary with the following Schema:

```
HumanPlayers: [
    {
        relayDestination: {
            name: PlayerDisplayName
            secretId: UUIDv4 secret ID for each player.
        }
    }
]
```