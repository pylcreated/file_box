function data = ConvertFun(dataOri,Logic)
%直接转置有些时候会导致复数元素变化！！！！
if Logic == 1 %列向量转行向量
    for i = 1:1:length(dataOri)
        data(1,i) = dataOri(i);
    end
elseif Logic ==0 %行向量转列向量
     for i = 1:1:length(dataOri)
        data(i,1) = dataOri(i);
     end   
end
end
