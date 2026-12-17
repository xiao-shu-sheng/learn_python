## 虚拟环境

| 工具 | 特点 | 使用场景 |
| --- | --- | --- |
| `venv` | Python 3.3+ 标准库自带，无需额外安装 | 日常项目隔离依赖，优先使用 |
| `virtualenv` | 第三方工具，支持更多 Python 版本和环境管理选项 | 需要兼容旧版 Python，或需要 `venv` 未提供的功能 |
| `conda` | 同时管理 Python 环境和软件包，也支持非 Python 依赖 | 数据科学、机器学习，或需要管理复杂依赖的项目 |
| poetry / uv | 依赖管理 + 打包一体化 | 工程化项目 |


## 创建虚拟环境

- 创建test环境：
```shell
  python -m venv test
```

- 激活test环境：
```shell
  .venv\Scripts\activate      # 非Windows: source .venv/bin/activate
```

- 确认
```shell
  which python
```

- 安装依赖
```shell
  pip install pandas requests
```

- 查看安装包
```shell
  pip list
```

- 退出环境
```shell
  deactivate
```

- 删除环境
```shell
  rmdir /test # 非windows rm -rf test
```

- 导出test的依赖
```shell
  source test/bin/activate
  pip freeze > requirement.txt
```

- 在新环境中一键还原
```shell
  python -m venv test
  source test/bin/activate
```

- virtualenv使用