%% reshape函数重构
function Ans = rreshape(Matrix, A, B)
    Size = size(Matrix);
    Ans = [];

    % 行向�?
    if Size(1) == 1
        % 行向量变成列向量
        if B == 1
            Ans = reshape(Matrix, A, B);
        % 行向量变成矩�?
        else
            Ans = reshape(Matrix, A, B).';
        end
    % 列向�?
    elseif Size(2) == 1
        % 列向量变成行向量
        if A == 1
            Ans = reshape(Matrix, A, B);
        % 列向量变成矩�?
        else
            Ans = reshape(Matrix, A, B).';
        end
    % 矩阵
    else
        % 矩阵和行列向量的转换
        Ans = reshape(Matrix.', A, B);
    end
end