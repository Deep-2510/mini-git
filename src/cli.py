#!/usr/bin/env python3
import argparse
import sys
import os

from .commands import MiniGitCommands

def main():
    parser = argparse.ArgumentParser(description="MiniGit - A simplified Git-like VCS")
    subparsers = parser.add_subparsers(dest='command', help='Command to execute')
    
    # Init command
    subparsers.add_parser('init', help='Initialize a new repository')
    
    # Commit command
    commit_parser = subparsers.add_parser('commit', help='Create a new commit')
    commit_parser.add_argument('-m', '--message', required=True, help='Commit message')
    commit_parser.add_argument('--author', default='Unknown', help='Commit author')
    
    # Log command
    subparsers.add_parser('log', help='Show commit history')
    
    # Status command
    subparsers.add_parser('status', help='Show working directory status')
    
    # Diff command
    diff_parser = subparsers.add_parser('diff', help='Show differences')
    diff_parser.add_argument('commit1', nargs='?', help='First commit hash')
    diff_parser.add_argument('commit2', nargs='?', help='Second commit hash')
    
    args = parser.parse_args()
    
    git = MiniGitCommands()
    
    try:
        if args.command == 'init':
            print(git.init())
        elif args.command == 'commit':
            print(git.commit(args.message, args.author))
        elif args.command == 'log':
            print(git.log())
        elif args.command == 'status':
            print(git.status())
        elif args.command == 'diff':
            print(git.diff(args.commit1, args.commit2))
        else:
            parser.print_help()
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == '__main__':
    main()