#!/usr/bin/env python3
"""
GeForce NOW Availability Monitor
Checks SteamDB for GeForce NOW/Steam Cloud Play availability
"""

import os
import sys
import json
import requests
from bs4 import BeautifulSoup
from datetime import datetime
import subprocess


class GFNMonitor:
    def __init__(self, steam_app_id):
        self.steam_app_id = steam_app_id
        self.steamdb_url = f"https://steamdb.info/app/{steam_app_id}/"
        self.status_file = "last_status.txt"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        }

    def fetch_page(self):
        """Fetch the SteamDB page"""
        try:
            response = requests.get(self.steamdb_url, headers=self.headers, timeout=30)
            response.raise_for_status()
            return response.text
        except requests.RequestException as e:
            print(f"Error fetching page: {e}")
            sys.exit(1)

    def check_gfn_availability(self, html_content):
        """Check if GeForce NOW is available on the page"""
        soup = BeautifulSoup(html_content, 'html.parser')

        # Get game name
        game_name = "Unknown Game"
        title_tag = soup.find('h1', {'itemprop': 'name'})
        if title_tag:
            game_name = title_tag.get_text(strip=True)

        # Look for GeForce NOW indicators
        gfn_available = False
        gfn_indicators = []

        # Check for "GeForce NOW" text in various places
        page_text = soup.get_text()
        if "GeForce NOW" in page_text or "NVIDIA GeForce NOW" in page_text:
            gfn_available = True
            gfn_indicators.append("GeForce NOW text found on page")

        # Check for Steam Cloud Play
        if "Steam Cloud Play" in page_text:
            gfn_available = True
            gfn_indicators.append("Steam Cloud Play found on page")

        # Look for specific configuration entries
        config_table = soup.find_all('table', {'class': 'table-hover'})
        for table in config_table:
            rows = table.find_all('tr')
            for row in rows:
                cells = row.find_all('td')
                if len(cells) >= 2:
                    key = cells[0].get_text(strip=True)
                    value = cells[1].get_text(strip=True)

                    # Check for GeForce NOW related keys
                    if 'geforce' in key.lower() or 'nvidia' in key.lower():
                        gfn_available = True
                        gfn_indicators.append(f"Found config: {key} = {value}")

                    # Check for cloud gaming related keys
                    if 'cloud' in key.lower() and 'gaming' in value.lower():
                        gfn_available = True
                        gfn_indicators.append(f"Found config: {key} = {value}")

        # Look for platform support icons or badges
        platforms = soup.find_all('a', {'class': 'badge'})
        for platform in platforms:
            platform_text = platform.get_text(strip=True)
            if 'GeForce' in platform_text or 'NVIDIA' in platform_text:
                gfn_available = True
                gfn_indicators.append(f"Platform badge: {platform_text}")

        return {
            'available': gfn_available,
            'game_name': game_name,
            'indicators': gfn_indicators,
            'checked_at': datetime.utcnow().isoformat()
        }

    def load_previous_status(self):
        """Load the previous status from file"""
        if not os.path.exists(self.status_file):
            return None

        try:
            with open(self.status_file, 'r') as f:
                data = json.load(f)
                return data
        except (json.JSONDecodeError, IOError):
            return None

    def save_status(self, status):
        """Save the current status to file"""
        with open(self.status_file, 'w') as f:
            json.dump(status, f, indent=2)

    def create_github_issue(self, status, previous_status):
        """Create a GitHub issue when status changes"""
        repo = os.environ.get('GITHUB_REPOSITORY')
        token = os.environ.get('GITHUB_TOKEN')

        if not repo or not token:
            print("GitHub repository or token not found in environment")
            return

        game_name = status['game_name']
        steam_app_id = self.steam_app_id

        if status['available']:
            title = f"🎮 GeForce NOW NOW AVAILABLE for {game_name}!"
            body = f"""## GeForce NOW Availability Alert 🎉

**Game:** {game_name}
**Steam App ID:** {steam_app_id}
**SteamDB URL:** {self.steamdb_url}
**Status:** ✅ **AVAILABLE**

### Detection Details
"""
            for indicator in status['indicators']:
                body += f"- {indicator}\n"

            body += f"""
### Previous Status
- **Was Available:** {'Yes' if previous_status and previous_status.get('available') else 'No'}
- **Last Checked:** {previous_status.get('checked_at', 'Never') if previous_status else 'Never'}

### Current Check
- **Checked At:** {status['checked_at']}

---
*This issue was automatically created by the GeForce NOW Availability Monitor*
"""
        else:
            # Only create issue if it WAS available before
            if not previous_status or not previous_status.get('available'):
                print("GeForce NOW not available, and it wasn't available before. No issue created.")
                return

            title = f"❌ GeForce NOW NO LONGER AVAILABLE for {game_name}"
            body = f"""## GeForce NOW Availability Alert ⚠️

**Game:** {game_name}
**Steam App ID:** {steam_app_id}
**SteamDB URL:** {self.steamdb_url}
**Status:** ❌ **NOT AVAILABLE**

### Previous Status
- **Was Available:** Yes
- **Last Checked:** {previous_status.get('checked_at', 'Unknown')}

### Current Check
- **Checked At:** {status['checked_at']}
- **Indicators Found:** None

---
*This issue was automatically created by the GeForce NOW Availability Monitor*
"""

        # Create issue using gh CLI
        try:
            # Use subprocess to call gh CLI
            result = subprocess.run(
                ['gh', 'issue', 'create',
                 '--title', title,
                 '--body', body,
                 '--label', 'gfn-monitor'],
                capture_output=True,
                text=True,
                check=True
            )
            print(f"✅ GitHub issue created: {result.stdout.strip()}")
        except subprocess.CalledProcessError as e:
            print(f"Error creating GitHub issue: {e}")
            print(f"stdout: {e.stdout}")
            print(f"stderr: {e.stderr}")
        except FileNotFoundError:
            print("Error: gh CLI not found")

    def run(self):
        """Main execution flow"""
        print(f"Checking GeForce NOW availability for Steam App ID: {self.steam_app_id}")
        print(f"URL: {self.steamdb_url}")

        # Fetch and parse the page
        html_content = self.fetch_page()
        current_status = self.check_gfn_availability(html_content)

        # Load previous status
        previous_status = self.load_previous_status()

        # Display current status
        print(f"\n{'='*60}")
        print(f"Game: {current_status['game_name']}")
        print(f"GeForce NOW Available: {current_status['available']}")
        if current_status['indicators']:
            print(f"Indicators found:")
            for indicator in current_status['indicators']:
                print(f"  - {indicator}")
        print(f"Checked at: {current_status['checked_at']}")
        print(f"{'='*60}\n")

        # Check if status changed
        status_changed = (
            previous_status is None or
            previous_status.get('available') != current_status['available']
        )

        if status_changed:
            print("📢 Status changed! Creating GitHub issue...")
            self.create_github_issue(current_status, previous_status)
        else:
            print("ℹ️  No status change detected. No notification sent.")

        # Save current status
        self.save_status(current_status)
        print("✅ Status saved to file.")


def main():
    if len(sys.argv) < 2:
        print("Usage: python check_game.py <steam_app_id>")
        print("Example: python check_game.py 3564740")
        sys.exit(1)

    steam_app_id = sys.argv[1]
    monitor = GFNMonitor(steam_app_id)
    monitor.run()


if __name__ == "__main__":
    main()
