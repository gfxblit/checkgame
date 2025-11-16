# GeForce NOW Availability Monitor

Automated monitoring system that tracks GeForce NOW availability for Steam games using GitHub Actions. The workflow checks SteamDB every 6 hours and creates GitHub issues when availability status changes.

## Features

- 🔄 Automated checks every 6 hours via GitHub Actions
- 🎮 Configurable Steam App ID (default: Where Winds Meet - 3564740)
- 📊 Tracks status changes in `last_status.txt`
- 📢 Creates GitHub issues only when status changes
- 🚀 Manual workflow dispatch for on-demand checks

## How It Works

1. **Scheduled Checks**: GitHub Actions runs every 6 hours (or on manual trigger)
2. **Web Scraping**: Python script fetches the SteamDB page and searches for GeForce NOW indicators
3. **Status Tracking**: Compares current status with previous status stored in `last_status.txt`
4. **Notifications**: Creates a GitHub issue if status has changed (available ↔ unavailable)

## Setup

### Prerequisites

- GitHub repository with Actions enabled
- Repository permissions for creating issues and committing files

### Installation

1. **Clone or fork this repository**

2. **Enable GitHub Actions**
   - Go to your repository's "Actions" tab
   - Enable workflows if not already enabled

3. **Verify permissions**
   - The workflow uses `GITHUB_TOKEN` which is automatically provided
   - Ensure your repository allows GitHub Actions to create issues:
     - Go to Settings → Actions → General
     - Under "Workflow permissions", select "Read and write permissions"
     - Check "Allow GitHub Actions to create and approve pull requests"

4. **Configure the game to monitor** (optional)
   - Edit `.github/workflows/check-gfn.yml`
   - Change `DEFAULT_STEAM_APP_ID` and `DEFAULT_GAME_NAME` environment variables
   - Or use manual workflow dispatch to specify different Steam App IDs

### Finding Steam App IDs

To find the Steam App ID for any game:

1. Visit the game's Steam store page
2. Look at the URL: `https://store.steampowered.com/app/XXXXXX/`
3. The number `XXXXXX` is the Steam App ID
4. Or search on [SteamDB](https://steamdb.info/)

## Usage

### Automatic Monitoring

The workflow runs automatically every 6 hours. No action needed!

### Manual Check

To manually trigger a check:

1. Go to the "Actions" tab in your repository
2. Select "GeForce NOW Availability Monitor" workflow
3. Click "Run workflow"
4. (Optional) Enter a different Steam App ID
5. Click "Run workflow" button

### Monitoring Different Games

**Option 1: Change the default game**

Edit `.github/workflows/check-gfn.yml`:

```yaml
env:
  DEFAULT_STEAM_APP_ID: '3564740'  # Change this
  DEFAULT_GAME_NAME: 'Where Winds Meet'  # Change this
```

**Option 2: Use workflow dispatch**

Run the workflow manually and specify the Steam App ID in the input field.

## File Structure

```
.
├── .github/
│   └── workflows/
│       └── check-gfn.yml          # GitHub Actions workflow
├── check_game.py                  # Python script for checking availability
├── requirements.txt               # Python dependencies
├── last_status.txt               # Status tracking file (auto-generated)
└── README.md                      # This file
```

## How Detection Works

The script searches for GeForce NOW availability indicators on the SteamDB page:

- "GeForce NOW" or "NVIDIA GeForce NOW" text
- "Steam Cloud Play" mentions
- Platform badges and icons
- Configuration entries related to cloud gaming

When any of these indicators are found, the game is marked as available on GeForce NOW.

## Notifications

When the status changes, a GitHub issue is automatically created with:

- ✅ **Available**: Issue created when GeForce NOW becomes available
- ❌ **No longer available**: Issue created if previously available game is removed

Each issue includes:
- Game name and Steam App ID
- Link to SteamDB page
- Detection details (what indicators were found)
- Timestamp of the check
- Previous status information

## Troubleshooting

### Workflow not running

- Check if GitHub Actions is enabled in your repository
- Verify the cron schedule in `.github/workflows/check-gfn.yml`
- Check the "Actions" tab for any error messages

### No issues being created

- Verify workflow permissions (Settings → Actions → General)
- Check that status actually changed between runs
- Look at workflow logs for error messages

### False positives/negatives

- SteamDB's page structure may change over time
- The script uses multiple detection methods to be more reliable
- Check workflow logs to see what was detected

## Customization

### Change check frequency

Edit the cron schedule in `.github/workflows/check-gfn.yml`:

```yaml
on:
  schedule:
    - cron: '0 */6 * * *'  # Every 6 hours
    # Examples:
    # - cron: '0 */3 * * *'  # Every 3 hours
    # - cron: '0 */12 * * *' # Every 12 hours
    # - cron: '0 0 * * *'    # Once per day at midnight
```

### Modify detection logic

Edit `check_game.py` and customize the `check_gfn_availability()` method to add or remove detection patterns.

## Local Testing

Test the script locally:

```bash
# Install dependencies
pip install -r requirements.txt

# Run the script
python check_game.py 3564740

# Check for a different game
python check_game.py 1234567
```

**Note:** Creating GitHub issues requires `GITHUB_TOKEN` and `GITHUB_REPOSITORY` environment variables, which are automatically set in GitHub Actions but need to be configured manually for local testing.

## Contributing

Feel free to submit issues or pull requests to improve the monitor!

## License

MIT License - feel free to use this for your own game monitoring needs!

## Examples

### Monitored Games

- **Where Winds Meet** (Steam ID: 3564740) - Default
- Add your own by changing the configuration or using workflow dispatch

## Credits

- Uses [SteamDB](https://steamdb.info/) for game information
- Powered by GitHub Actions
