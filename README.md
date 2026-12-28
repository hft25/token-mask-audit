# Token Mask Audit · 按位核对约束解码候选与选中词元

我用它核对一条解码记录。给定采样前的压缩掩码，程序判断选中的 token 是否在允许集合中，并报告该步可选词元数。无需执行模型推理。

## 快速试用

在仓库根目录使用 Python 3.10+。主程序与单元测试只需要标准库。

```sh
python -B mask_check.py sample.jsonl
python -B -m unittest -v
```

## ✨ 改进点 (My Contributions)

- `mask_check.py` 直接按 token 编号定位 32 位字和位偏移，支持有符号 int32 的负数表示。
- 用 bit_count 统计每个字中的有效位，最后一个字按词表大小裁剪，避免把填充位算成可选词元。
- 按行处理 JSONL，输出记录 ID、选中编号、允许标志及候选数，无需创建词表长度的布尔数组。

## 输入、结果与验证

每行提供 id、正整数 vocab_size、采样前的一行 words 和零基 token。words 长度等于词表大小除以 32 向上取整，最低位对应每组第一个词元。只接受有符号 32 位整数。

样例 `[-2147483648, -1]` 在 33 个词元中只允许 31 和 32。若直接统计两个完整字会得到 33 个置位，实际有 31 个是填充。另一条 `[0, -2]` 没有合法候选。无效输入退出 2，先前的输出可能已写出。正常退出 0。

`test_mask.py` 逐位对照独立字节展开。可选 `python -B check_torch.py /path/to/xgrammar` 需要 PyTorch，直接加载指定可信源码的 Torch 内核。与 9 种词表长度共 5,130 个位置对照一致。只核对已导出掩码，不验证语法编译、终止条件或整段文本。

## 来源与许可

个人独立实现和合成样例采用 [MIT](LICENSE) © 2026 hft25。设计参考 [mlc-ai/xgrammar](https://github.com/mlc-ai/xgrammar/tree/91c318a)（Apache-2.0，XGrammar 项目贡献者）。仓库未包含上游实现、模型或生产数据。
