"""
File system utilities for CodeBase Assistant
"""

import os
import glob
from pathlib import Path
from typing import List, Optional, Dict, Any
import fnmatch


class FileSystem:
    """File system operations for codebase analysis"""
    
    def __init__(self):
        self.supported_extensions = ['.py', '.pyi']
        self.ignore_patterns = [
            '**/__pycache__/**',
            '**/.git/**',
            '**/node_modules/**',
            '**/dist/**',
            '**/build/**',
            '**/coverage/**',
            '**/.pytest_cache/**',
            '**/.mypy_cache/**',
            '**/.tox/**',
            '**/venv/**',
            '**/env/**',
            '**/.venv/**',
            '**/site-packages/**',
            '**/*.pyc',
            '**/*.pyo',
            '**/*.pyd',
            '**/*.so',
            '**/*.dll',
            '**/*.dylib'
        ]
    
    def scan_codebase(self, codebase_path: Path) -> List[Path]:
        """Scan codebase and return relevant Python files"""
        try:
            files = []
            
            for ext in self.supported_extensions:
                pattern = f"**/*{ext}"
                matches = glob.glob(str(codebase_path / pattern), recursive=True)
                files.extend([Path(match) for match in matches])
            
            # Filter out ignored files
            filtered_files = []
            for file_path in files:
                if not self._should_ignore(file_path):
                    filtered_files.append(file_path)
            
            return sorted(filtered_files)
            
        except Exception as e:
            raise Exception(f"Failed to scan codebase: {e}")
    
    def read_file(self, file_path: Path) -> str:
        """Read file content"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except UnicodeDecodeError:
            # Try with different encoding
            try:
                with open(file_path, 'r', encoding='latin-1') as f:
                    return f.read()
            except Exception as e:
                raise Exception(f"Failed to read file {file_path}: {e}")
        except Exception as e:
            raise Exception(f"Failed to read file {file_path}: {e}")
    
    def write_file(self, file_path: Path, content: str) -> None:
        """Write content to file"""
        try:
            file_path.parent.mkdir(parents=True, exist_ok=True)
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
        except Exception as e:
            raise Exception(f"Failed to write file {file_path}: {e}")
    
    def file_exists(self, file_path: Path) -> bool:
        """Check if file exists"""
        return file_path.exists()
    
    def get_file_stats(self, file_path: Path) -> Dict[str, Any]:
        """Get file statistics"""
        try:
            stat = file_path.stat()
            return {
                'size': stat.st_size,
                'created': stat.st_ctime,
                'modified': stat.st_mtime,
                'is_file': file_path.is_file(),
                'is_directory': file_path.is_dir()
            }
        except Exception as e:
            raise Exception(f"Failed to get file stats for {file_path}: {e}")
    
    def list_directory(self, dir_path: Path) -> List[Dict[str, Any]]:
        """List directory contents"""
        try:
            items = []
            for item in dir_path.iterdir():
                try:
                    stat = item.stat()
                    items.append({
                        'name': item.name,
                        'path': str(item),
                        'is_file': item.is_file(),
                        'is_directory': item.is_dir(),
                        'size': stat.st_size,
                        'modified': stat.st_mtime
                    })
                except (OSError, PermissionError):
                    # Skip files we can't access
                    continue
            
            # Sort: directories first, then files, both alphabetically
            items.sort(key=lambda x: (not x['is_directory'], x['name'].lower()))
            return items
            
        except Exception as e:
            raise Exception(f"Failed to list directory {dir_path}: {e}")
    
    def create_directory(self, dir_path: Path) -> None:
        """Create directory recursively"""
        try:
            dir_path.mkdir(parents=True, exist_ok=True)
        except Exception as e:
            raise Exception(f"Failed to create directory {dir_path}: {e}")
    
    def delete_file(self, file_path: Path) -> None:
        """Delete file or directory"""
        try:
            if file_path.is_file():
                file_path.unlink()
            elif file_path.is_dir():
                import shutil
                shutil.rmtree(file_path)
        except Exception as e:
            raise Exception(f"Failed to delete {file_path}: {e}")
    
    def copy_file(self, src: Path, dest: Path) -> None:
        """Copy file or directory"""
        try:
            import shutil
            if src.is_file():
                shutil.copy2(src, dest)
            elif src.is_dir():
                shutil.copytree(src, dest, dirs_exist_ok=True)
        except Exception as e:
            raise Exception(f"Failed to copy {src} to {dest}: {e}")
    
    def move_file(self, src: Path, dest: Path) -> None:
        """Move file or directory"""
        try:
            import shutil
            shutil.move(str(src), str(dest))
        except Exception as e:
            raise Exception(f"Failed to move {src} to {dest}: {e}")
    
    def get_relative_path(self, from_path: Path, to_path: Path) -> str:
        """Get relative path between two paths"""
        try:
            return os.path.relpath(str(to_path), str(from_path))
        except ValueError:
            # Paths are on different drives (Windows)
            return str(to_path)
    
    def get_file_extension(self, file_path: Path) -> str:
        """Get file extension"""
        return file_path.suffix
    
    def get_file_name(self, file_path: Path) -> str:
        """Get file name without extension"""
        return file_path.stem
    
    def get_directory_name(self, file_path: Path) -> str:
        """Get directory name"""
        return file_path.parent.name
    
    def is_absolute_path(self, file_path: Path) -> bool:
        """Check if path is absolute"""
        return file_path.is_absolute()
    
    def normalize_path(self, file_path: Path) -> Path:
        """Normalize path"""
        return file_path.resolve()
    
    def join_path(self, *paths) -> Path:
        """Join paths"""
        return Path(*paths)
    
    def format_file_size(self, bytes_size: int) -> str:
        """Format file size in human readable format"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if bytes_size < 1024.0:
                return f"{bytes_size:.1f} {unit}"
            bytes_size /= 1024.0
        return f"{bytes_size:.1f} TB"
    
    def is_supported_file(self, file_path: Path) -> bool:
        """Check if file is a supported Python file"""
        return file_path.suffix in self.supported_extensions
    
    def get_file_type(self, file_path: Path) -> str:
        """Get file type based on extension"""
        ext = file_path.suffix.lower()
        if ext == '.py':
            return 'python'
        elif ext == '.pyi':
            return 'python-stub'
        else:
            return 'unknown'
    
    def _should_ignore(self, file_path: Path) -> bool:
        """Check if file should be ignored based on patterns"""
        file_str = str(file_path)
        
        for pattern in self.ignore_patterns:
            if fnmatch.fnmatch(file_str, pattern):
                return True
        
        # Additional checks
        if file_path.name.startswith('.'):
            return True
        
        return False
