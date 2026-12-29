## 问题：

uv 安装依赖老是报：warning: Failed to hardlink files; falling back to full copy. This may lead to degraded performance.         If the cache and target directories are on different filesystems, hardlinking may not be supported.         If this is intentional, set `export UV_LINK_MODE=copy` or use `--link-mode=copy` to suppress this warning. 怎么办

## 解决办法：

出现这个警告是因为 **`uv` 的缓存目录与当前项目的虚拟环境目录不在同一个磁盘分区（或文件系统）中**，导致系统无法使用高速的“硬链接（Hardlink）”，只能退回到完整复制模式。在 Windows 上（例如缓存默认在 `C` 盘，而你的代码项目在 `D` 盘）尤其常见。

这只是一个提示性能略有下降的警告，**不会影响依赖的正常安装和使用**。你可以根据实际需求选择以下任意一种方法彻底解决：

方法一：将 `uv` 缓存目录移动到项目所在盘（推荐，速度最快）

如果你经常在 `D` 盘（或其他非系统盘）开发项目，把缓存也移到同一个盘，既能消除警告，又能享受极速安装体验，还能节省 `C` 盘空间。

- **Windows（PowerShell 永久设置，需重启终端生效）**：

  powershell

  ```
  [System.Environment]::SetEnvironmentVariable("UV_CACHE_DIR", "D:\uv-cache", "User")
  ```

   

  *(注：你可以将 `D:\uv-cache` 替换为你项目所在盘的任意路径)*

- **macOS / Linux（写入 `~/.bashrc` 或 `~/.zshrc`）**：

  

  bash

  ```
  echo 'export UV_CACHE_DIR="/path/to/same/disk/uv-cache"' >> ~/.zshrc
  source ~/.zshrc
  ```

   

方法二：全局配置切换为复制模式（最省事，消除警告）

如果你不在意多花一点点复制文件的时间，且不想移动缓存位置，可以直接让 `uv` 默认使用 `copy` 模式来屏蔽警告。

- **Windows（PowerShell 永久设置，需重启终端生效）**：

  powershell

  ```
  [System.Environment]::SetEnvironmentVariable("UV_LINK_MODE", "copy", "User")
  ```

   

- **macOS / Linux（写入 `~/.bashrc` 或 `~/.zshrc`）**：

  

  bash

  ```
  echo 'export UV_LINK_MODE=copy' >> ~/.zshrc
  source ~/.zshrc
  ```

   

方法三：仅在当前项目配置文件中生效

如果你只想针对当前这一个项目消除警告，可以在项目根目录下的 `pyproject.toml` 文件中添加以下配置：

toml

```
[tool.uv]
link-mode = "copy"
```

 

*(注：如果是使用 WSL2 并在 `/mnt/c/` 或 `/mnt/d/` 等挂载的 Windows 目录下运行 `uv`，由于跨文件系统限制，建议直接使用**方法二**或把项目放到 WSL 的 Linux 原生目录如 `~/projects` 下。)*

## 那么如何查看uv当前的缓存在哪里？

使用这个命令

```
uv cache dir
```

![image-20261229130953959](./uv因为缓存网站问题警告解决.assets/image-20261229130953959.png)

## **Windows（PowerShell 永久设置，需重启终端生效）**：把它移动到g:\uv\cache

### powershell

```
[System.Environment]::SetEnvironmentVariable("UV_CACHE_DIR", "g:\uv\cache", "User")
```

 ![image-20261229131206751](./uv因为缓存网站问题警告解决.assets/image-20261229131206751.png)