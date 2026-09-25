function [actual,temp1] = draw_ris_dir(R, C, index)
    % lambda:%波长
    % d:阵元间距（即阵元大小）,单位为m
    % R:%馈源与平面阵列的距离，单位为m
    % Nx:x轴阵元数
    % Ny:y轴阵元数
    global d;
    global BB;
    global f;
    global lambda;
    global Nx
    global Ny
    NA=181;
    NE=181;
    %%输入转弧度制
    C=reshape(C,Nx,Ny).';
    C=angle(C);
    
    %%
    position_x=Nx*d/2+0;
    position_y=Ny*d/2;%馈源位置
    D0=zeros(Ny,Nx);
    
    for i=1:Ny
        for j=1:Nx
            dy=d/2+(i-1)*d-position_y;
            dx=d/2+(j-1)*d-position_x;
            D0(i,j)=sqrt(dy^2+dx^2+R^2);
        end
    end
    
    D=2*pi/lambda*D0;%发送波束的实际相位
    
    D = 0;
    actual=C+D;
    actual=mod(actual,2*pi);
    actual=actual*lambda/(2*pi);
    
    %%
    phi = linspace(-pi/2,pi/2,NA);
    theta = linspace(-pi/2,pi/2,NE);
    aa = d/2:d:(Ny-1)*d+d/2;
    DD1 = repmat(aa',1,Nx);
    bb = d/2:d:(Nx-1)*d+d/2;
    DD2 = repmat(bb,Ny,1);
    DD = DD1+sqrt(-1).*DD2;
    
    for jj = 1:length(phi)
        for ii = 1:length(theta)
            pattern0 = exp(sqrt(-1) *2*pi/lambda*(sin(theta(ii))*sin(phi(jj))*real(DD)+sin(theta(ii))*cos(phi(jj))*imag(DD)...
                -actual));
            pattern(jj,ii) = sum(sum(pattern0));
        end
    end
    
    %%
    max_p=max(max(abs(pattern)));
    pattern_dbw=20*log10(abs(pattern)/max_p+eps);%;
%     number=find(pattern_dbw<-50);
%     g_temp=-50+unifrnd(-1,1,1,length(number) );
%     
%     for ii=1:length(number)
%         pattern_dbw(number(ii) ) =g_temp(ii) ;
%     end
    
    figure;
    subplot(3,1,1);
    mesh(theta*180/pi,phi*180/pi,pattern_dbw);
    xlabel('俯仰角');
    ylabel('方位角');
    view([0,90]);

    for n=1:length(theta)
        for m=1:length(phi)
            if n==91
                temp1(m)=pattern_dbw(n,m);
            end
        end
    end
    
    n = find(temp1 == max(temp1));
    thetaMain = theta(n)*180/pi
%     MSR = sum(temp1(n-5:n+5))/sum(temp1([1:n-6 n+6:end]))
    
    
    subplot(3,1,2);
    plot(theta*180/pi,temp1);

%     subplot(2,2,3);
%     theta2 = -90:1:90;
%     phi2 = -90:1:90;
%     patternCustom(pattern_dbw,theta2,phi2);

     subplot(3,1,3);
     mesh(theta*180/pi,phi*180/pi,angle(pattern));
    xlabel('俯仰角');
    ylabel('方位角');
    view([0,90]);

      for n=1:length(theta)
        for m=1:length(phi)
            if n==91
                temp1(m)=angle(pattern(n,m));
            end
        end
      end
      temp1=unwrap(temp1,pi,2);
%       figure
%     plot(theta*180/pi,temp1);
end

