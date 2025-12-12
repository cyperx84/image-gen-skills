#!/usr/bin/env python3
"""
CLI entry point for image generation and editing.

Usage:
    # Generate
    imagegen generate "a sunset over mountains"
    imagegen generate "cyberpunk city" --provider google-pro --resolution 4K
    
    # Edit
    imagegen edit "add a wizard hat" --input photo.png
    imagegen edit "make it night time" --input scene.png --provider google-pro
"""

import asyncio
import sys
from pathlib import Path

# Add parent to path for local development
sys.path.insert(0, str(Path(__file__).parent))

import argparse
from imagegen import generate, edit, ImageGenConfig


def create_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Generate and edit images with AI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Commands")
    
    # Generate subcommand
    gen_parser = subparsers.add_parser(
        "generate", 
        aliases=["gen", "g"],
        help="Generate image from text prompt"
    )
    gen_parser.add_argument(
        "prompt",
        help="Text description of the image to generate"
    )
    gen_parser.add_argument(
        "-p", "--provider",
        choices=["google", "google-pro", "replicate", "together"],
        help="Provider (google=Nano Banana, google-pro=Nano Banana Pro)"
    )
    gen_parser.add_argument(
        "-o", "--output",
        help="Output path (file or directory)"
    )
    gen_parser.add_argument(
        "--aspect",
        default="1:1",
        help="Aspect ratio (1:1, 16:9, 9:16, 4:3, 3:4, etc.)"
    )
    gen_parser.add_argument(
        "--resolution",
        choices=["1K", "2K", "4K"],
        default="1K",
        help="Resolution (Nano Banana Pro only)"
    )
    gen_parser.add_argument(
        "--search",
        action="store_true",
        help="Enable Google Search grounding (Nano Banana Pro only)"
    )
    gen_parser.add_argument(
        "--markdown",
        action="store_true",
        help="Output only the markdown embed syntax"
    )
    
    # Edit subcommand
    edit_parser = subparsers.add_parser(
        "edit",
        aliases=["e"],
        help="Edit image(s) with text prompt"
    )
    edit_parser.add_argument(
        "prompt",
        help="Text description of the edit to make"
    )
    edit_parser.add_argument(
        "-i", "--input",
        dest="input_images",
        action="append",
        required=True,
        help="Input image(s) to edit (can specify multiple)"
    )
    edit_parser.add_argument(
        "-p", "--provider",
        choices=["google", "google-pro"],
        default="google-pro",
        help="Provider (default: google-pro for better editing)"
    )
    edit_parser.add_argument(
        "-o", "--output",
        help="Output path (file or directory)"
    )
    edit_parser.add_argument(
        "--aspect",
        default="1:1",
        help="Aspect ratio for output"
    )
    edit_parser.add_argument(
        "--resolution",
        choices=["1K", "2K", "4K"],
        default="1K",
        help="Resolution (Nano Banana Pro only)"
    )
    edit_parser.add_argument(
        "--markdown",
        action="store_true",
        help="Output only the markdown embed syntax"
    )
    
    # Config subcommand
    config_parser = subparsers.add_parser(
        "config",
        help="Show current configuration"
    )
    config_parser.add_argument(
        "--init",
        action="store_true",
        help="Create example config file"
    )
    
    return parser


async def run_generate(args: argparse.Namespace) -> int:
    """Run generate command."""
    try:
        result = await generate(
            prompt=args.prompt,
            provider=args.provider,
            output_path=args.output,
            aspect_ratio=args.aspect,
            image_size=args.resolution,
            use_search=args.search,
        )
        
        if args.markdown:
            print(result.markdown)
        else:
            print(f"✓ Generated image: {result.image_path}")
            print(f"  Provider: {result.provider} ({result.model})")
            print(f"  Markdown: {result.markdown}")
        
        return 0
        
    except ValueError as e:
        print(f"Configuration error: {e}", file=sys.stderr)
        return 1
    except RuntimeError as e:
        print(f"Generation error: {e}", file=sys.stderr)
        return 2


async def run_edit(args: argparse.Namespace) -> int:
    """Run edit command."""
    try:
        result = await edit(
            prompt=args.prompt,
            input_images=args.input_images,
            provider=args.provider,
            output_path=args.output,
            aspect_ratio=args.aspect,
            image_size=args.resolution,
        )
        
        if args.markdown:
            print(result.markdown)
        else:
            print(f"✓ Edited image: {result.image_path}")
            print(f"  Provider: {result.provider} ({result.model})")
            print(f"  Input(s): {', '.join(args.input_images)}")
            print(f"  Markdown: {result.markdown}")
        
        return 0
        
    except ValueError as e:
        print(f"Configuration error: {e}", file=sys.stderr)
        return 1
    except RuntimeError as e:
        print(f"Edit error: {e}", file=sys.stderr)
        return 2
    except NotImplementedError as e:
        print(f"Not supported: {e}", file=sys.stderr)
        return 3


def run_config(args: argparse.Namespace) -> int:
    """Run config command."""
    if args.init:
        config_path = Path(".imagegen.yaml")
        if config_path.exists():
            print(f"Config already exists: {config_path}", file=sys.stderr)
            return 1
        
        # Write default config
        config_path.write_text("""\
# Image Generation Configuration
default_provider: google
output_dir: ./attachments
filename_pattern: "{timestamp}_{prompt_slug}"

providers:
  google:
    model: gemini-2.5-flash-image
    api_key_env: GEMINI_API_KEY
  google-pro:
    model: gemini-3-pro-image-preview
    api_key_env: GEMINI_API_KEY
  replicate:
    model: black-forest-labs/flux-schnell
    api_key_env: REPLICATE_API_TOKEN
  together:
    model: black-forest-labs/FLUX.1-schnell
    api_key_env: TOGETHER_API_KEY
""")
        print(f"✓ Created config: {config_path}")
        return 0
    
    # Show current config
    config = ImageGenConfig.load()
    print(f"Default provider: {config.default_provider}")
    print(f"Output directory: {config.output_dir}")
    print(f"Filename pattern: {config.filename_pattern}")
    print("\nProviders:")
    for name, pconfig in config.providers.items():
        api_key = pconfig.get_api_key()
        status = "✓" if api_key else "✗"
        print(f"  {status} {name}: {pconfig.model} ({pconfig.api_key_env})")
    
    return 0


async def main() -> int:
    parser = create_parser()
    args = parser.parse_args()
    
    if args.command in ("generate", "gen", "g"):
        return await run_generate(args)
    elif args.command in ("edit", "e"):
        return await run_edit(args)
    elif args.command == "config":
        return run_config(args)
    else:
        # Default to generate if prompt-like first arg
        if len(sys.argv) > 1 and not sys.argv[1].startswith("-"):
            # Reparse as generate
            sys.argv.insert(1, "generate")
            args = parser.parse_args()
            return await run_generate(args)
        
        parser.print_help()
        return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
