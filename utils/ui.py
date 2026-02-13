"""
User Interface Module

Handles user interaction, menus, and console output formatting.
"""

import os
import sys
from typing import Optional, List, Callable
from pathlib import Path


class UserInterface:
    """Manages user interaction and console output."""
    
    @staticmethod
    def clear_screen():
        """Clear the console screen."""
        os.system('cls' if os.name == 'nt' else 'clear')
    
    @staticmethod
    def print_header(title: str, width: int = 70):
        """Print a formatted header."""
        print("\n" + "=" * width)
        print(title.center(width))
        print("=" * width + "\n")
    
    @staticmethod
    def print_section(title: str, width: int = 70):
        """Print a section divider."""
        print("\n" + "-" * width)
        print(title)
        print("-" * width)
    
    @staticmethod
    def print_success(message: str):
        """Print a success message."""
        print(f"✓ {message}")
    
    @staticmethod
    def print_error(message: str):
        """Print an error message."""
        print(f"✗ ERROR: {message}")
    
    @staticmethod
    def print_warning(message: str):
        """Print a warning message."""
        print(f"⚠ WARNING: {message}")
    
    @staticmethod
    def print_info(message: str):
        """Print an info message."""
        print(f"ℹ {message}")
    
    @staticmethod
    def show_menu(title: str, options: List[str]) -> int:
        """
        Display a menu and get user selection.
        
        Args:
            title: Menu title
            options: List of menu options
            
        Returns:
            Selected option index (0-based), or -1 for invalid input
        """
        UserInterface.print_header(title)
        
        for idx, option in enumerate(options, start=1):
            print(f"  {idx}. {option}")
        
        print(f"  0. Exit")
        print()
        
        try:
            choice = input("Enter your choice: ").strip()
            
            if choice == '0':
                return 0
            
            choice_num = int(choice)
            
            if 1 <= choice_num <= len(options):
                return choice_num
            else:
                UserInterface.print_error(f"Invalid choice. Please enter 1-{len(options)} or 0 to exit.")
                return -1
                
        except ValueError:
            UserInterface.print_error("Invalid input. Please enter a number.")
            return -1
        except KeyboardInterrupt:
            print("\n\nOperation cancelled by user.")
            return 0
    
    @staticmethod
    def get_input(
        prompt: str,
        default: Optional[str] = None,
        validator: Optional[Callable[[str], bool]] = None
    ) -> Optional[str]:
        """
        Get input from user with optional validation.
        
        Args:
            prompt: Input prompt
            default: Default value if user presses Enter
            validator: Optional validation function
            
        Returns:
            User input or None if cancelled
        """
        try:
            if default:
                prompt_text = f"{prompt} [{default}]: "
            else:
                prompt_text = f"{prompt}: "
            
            user_input = input(prompt_text).strip()
            
            if not user_input and default:
                user_input = default
            
            if validator and user_input:
                if not validator(user_input):
                    UserInterface.print_error("Invalid input")
                    return None
            
            return user_input
            
        except KeyboardInterrupt:
            print("\n\nOperation cancelled by user.")
            return None
    
    @staticmethod
    def get_directory_path(
        prompt: str = "Enter directory path",
        must_exist: bool = True,
        default: Optional[str] = None
    ) -> Optional[str]:
        """
        Get a directory path from user.
        
        Args:
            prompt: Input prompt
            must_exist: Whether directory must already exist
            default: Default directory path
            
        Returns:
            Directory path or None if cancelled
        """
        while True:
            path = UserInterface.get_input(prompt, default)
            
            if path is None:
                return None
            
            if not path:
                UserInterface.print_error("Path cannot be empty")
                continue
            
            # Expand user and environment variables
            path = os.path.expanduser(os.path.expandvars(path))
            
            if must_exist:
                if not os.path.exists(path):
                    UserInterface.print_error(f"Directory does not exist: {path}")
                    retry = input("Try again? (y/n): ").strip().lower()
                    if retry != 'y':
                        return None
                    continue
                
                if not os.path.isdir(path):
                    UserInterface.print_error(f"Not a directory: {path}")
                    retry = input("Try again? (y/n): ").strip().lower()
                    if retry != 'y':
                        return None
                    continue
            
            return os.path.abspath(path)
    
    @staticmethod
    def select_from_list(
        title: str,
        items: List[str],
        allow_custom: bool = False
    ) -> Optional[str]:
        """
        Let user select from a list of items.
        
        Args:
            title: Selection title
            items: List of items to choose from
            allow_custom: Allow user to enter custom value
            
        Returns:
            Selected item or None if cancelled
        """
        if not items:
            UserInterface.print_warning("No items available")
            return None
        
        UserInterface.print_section(title)
        
        for idx, item in enumerate(items, start=1):
            print(f"  {idx}. {item}")
        
        if allow_custom:
            print(f"  0. Enter custom path")
        
        print()
        
        try:
            choice = input("Enter your choice: ").strip()
            
            if allow_custom and choice == '0':
                return UserInterface.get_input("Enter custom path")
            
            choice_num = int(choice)
            
            if 1 <= choice_num <= len(items):
                return items[choice_num - 1]
            else:
                UserInterface.print_error(f"Invalid choice. Please enter 1-{len(items)}")
                return None
                
        except ValueError:
            UserInterface.print_error("Invalid input. Please enter a number.")
            return None
        except KeyboardInterrupt:
            print("\n\nOperation cancelled by user.")
            return None
    
    @staticmethod
    def confirm(prompt: str, default: bool = False) -> bool:
        """
        Ask user for yes/no confirmation.
        
        Args:
            prompt: Confirmation prompt
            default: Default value if user just presses Enter
            
        Returns:
            True for yes, False for no
        """
        default_str = "Y/n" if default else "y/N"
        
        try:
            response = input(f"{prompt} ({default_str}): ").strip().lower()
            
            if not response:
                return default
            
            return response in ('y', 'yes')
            
        except KeyboardInterrupt:
            print("\n\nOperation cancelled by user.")
            return False
    
    @staticmethod
    def print_statistics(stats: dict, title: str = "Statistics"):
        """
        Print formatted statistics.
        
        Args:
            stats: Dictionary of statistics
            title: Statistics section title
        """
        UserInterface.print_section(title)
        
        for key, value in stats.items():
            # Format key (convert underscores to spaces, capitalize)
            formatted_key = key.replace('_', ' ').capitalize()
            print(f"  {formatted_key}: {value}")
        
        print()
    
    @staticmethod
    def show_progress_message(current: int, total: int, message: str):
        """
        Show a simple progress message.
        
        Args:
            current: Current progress
            total: Total items
            message: Status message
        """
        percent = (current / total * 100) if total > 0 else 0
        print(f"[{current}/{total} - {percent:.1f}%] {message}")
